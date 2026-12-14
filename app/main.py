# ---- main.py: Vitrin web sunucusu (FastAPI) ----
# Tarayıcı fotoğrafı gönderir -> seçilen yöntem çalışır -> şeffaf PNG + maske geri döner.
# Her şey bu bilgisayarda (localhost) çalışır; internet / GPU gerekmez.
import base64
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.methods import METHODS, public_list
from src.image_io import encode_image

STATIC = Path(__file__).parent / "static"
EXAMPLES_DIR = Path("data/ecommerce_test/images")
MAX_BYTES = 15 * 1024 * 1024
# Demo için seçilmiş örnekler (her kategoriden bir tane, ilginç olanlar)
EXAMPLES = ["ayakkabi_01", "canta_02", "saat_taki_03", "kozmetik_08", "elektronik_09", "giyim_10"]


# ---- 1. Açılışta U-Net'i ısıt: ilk demo tıklaması yavaş olmasın ----
@asynccontextmanager
async def lifespan(app):
    if METHODS["unet"]["available"]:
        METHODS["unet"]["fn"](np.full((64, 64, 3), 255, np.uint8))
        print("U-Net yüklendi ve hazır.")
    yield


app = FastAPI(title="Vitrin", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


def b64png(img):
    return "data:image/png;base64," + base64.b64encode(encode_image(img, ".png")).decode()


# ---- 2. Sayfa ve yardımcı uç noktalar ----
@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/methods")
def methods():
    return public_list()


# Test setindeki örnek fotoğraflar (klasör yoksa boş liste: site yine çalışır)
@app.get("/api/examples")
def examples():
    return [{"ad": ad, "url": f"/examples/{ad}.jpg"} for ad in EXAMPLES if (EXAMPLES_DIR / f"{ad}.jpg").exists()]


@app.get("/examples/{dosya}")
def example_file(dosya: str):
    yol = EXAMPLES_DIR / Path(dosya).name                         # Path(...).name: klasör dışına çıkılmasın
    if yol.suffix.lower() != ".jpg" or not yol.exists():
        raise HTTPException(404, "Örnek bulunamadı")
    return FileResponse(yol)


# ---- 3. Arka plan kaldırma ----
# Normal def: FastAPI bunu ayrı bir thread'de çalıştırır, GrabCut'ın 1-2 saniyesi sunucuyu kilitlemez.
@app.post("/api/remove")
def remove(file: UploadFile = File(...), method: str = Form(...)):
    m = METHODS.get(method)
    if m is None:
        raise HTTPException(400, f"Bilinmeyen yöntem: {method}")
    if not m["available"]:
        raise HTTPException(503, f"{m['ad']} kullanılamıyor: {m['neden']}")
    if (file.content_type or "") not in ("image/png", "image/jpeg"):
        raise HTTPException(400, "Sadece PNG veya JPEG yükleyebilirsiniz.")
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "Dosya 15 MB'tan büyük olamaz.")

    try:
        sonuc = m["fn"](data)
    except ValueError as e:                                       # Bozuk / görüntü olmayan dosya
        raise HTTPException(400, f"Görüntü okunamadı: {e}")

    h, w = sonuc.size
    return {
        "method": method,
        "ad": m["ad"],
        "sure_ms": round(sonuc.timings_ms["total"]),
        "boyut": [w, h],
        "rgba_png": b64png(sonuc.rgba),
        "mask_png": b64png(sonuc.mask),
        "raw_mask_png": b64png(sonuc.raw_mask) if m["son_islem"] else None,
    }
