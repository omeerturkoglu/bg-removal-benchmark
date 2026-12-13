# ---- predict_folder.py: bir klasördeki tüm fotoğraflara U-Net uygula, sonuçları kaydet ----
# Gerçek maske olmadan da modelin nasıl çalıştığını görmek için: her fotoğraf için maske, şeffaf PNG
# ve kategori başına karşılaştırma ızgarası (orijinal | maske | dekupe) üretir.
# Kullanım: python scripts/predict_folder.py [girdi_klasörü] [çıktı_klasörü] [model.pth]
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))     # src/ import edilebilsin
from src.metrics import Timer
from src.unet import load_unet, predict

GIRDI = Path(sys.argv[1] if len(sys.argv) > 1 else "data/ecommerce_test/images")
CIKTI = Path(sys.argv[2] if len(sys.argv) > 2 else "results/ornek_ciktilar/ecommerce_unet_v1")
MODEL = sys.argv[3] if len(sys.argv) > 3 else "models/best.pth"
HUCRE = 260


# ---- 1. Yardımcılar ----
# Şeffaflığı göstermek için dama tahtası zemin (Photoshop'taki gibi)
def dama(h, w, kare=16):
    y, x = np.indices((h, w)) // kare
    return np.where(((y + x) % 2)[..., None] == 0, 255, 205).astype(np.uint8).repeat(3, axis=2)


# Görüntüyü oranını bozmadan HUCRE x HUCRE kareye sığdır
def kareye_sigdir(img):
    h, w = img.shape[:2]
    s = HUCRE / max(h, w)
    img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    kare = np.full((HUCRE, HUCRE, 3), 255, np.uint8)
    y, x = (HUCRE - img.shape[0]) // 2, (HUCRE - img.shape[1]) // 2
    kare[y:y + img.shape[0], x:x + img.shape[1]] = img
    return kare


# ---- 2. Ana döngü ----
def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = load_unet(MODEL, device)
    (CIKTI / "maskeler").mkdir(parents=True, exist_ok=True)
    (CIKTI / "seffaf_png").mkdir(exist_ok=True)
    predict(model, np.zeros((320, 320, 3), np.uint8), device)     # Isınma: ilk çağrı süreyi bozmasın

    satirlar, sureler = defaultdict(list), []
    for p in sorted(GIRDI.glob("*.jpg")):
        bgr = cv2.imread(str(p))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        with Timer() as t:
            prob = predict(model, rgb, device)                    # 0-1, yumuşak kenarlı
        sureler.append(t.ms)

        alfa = (prob * 255).astype(np.uint8)
        cv2.imwrite(str(CIKTI / "maskeler" / f"{p.stem}.png"), alfa)
        cv2.imwrite(str(CIKTI / "seffaf_png" / f"{p.stem}.png"), np.dstack([bgr, alfa]))   # RGBA

        # Dekupe görünümü: ürün dama tahtası üstünde (şeffaf kısım görünsün)
        a = prob[..., None]
        dekupe = (bgr * a + dama(*bgr.shape[:2]) * (1 - a)).astype(np.uint8)
        maske_rgb = cv2.cvtColor(alfa, cv2.COLOR_GRAY2BGR)
        satir = np.hstack([kareye_sigdir(bgr), kareye_sigdir(maske_rgb), kareye_sigdir(dekupe)])
        cv2.putText(satir, p.stem, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        satirlar[p.stem.rsplit("_", 1)[0]].append(satir)

    # ---- 3. Kategori başına ızgara: her satır = orijinal | maske | dekupe ----
    for kategori, liste in satirlar.items():
        ayrac = np.full((6, liste[0].shape[1], 3), 255, np.uint8)
        izgara = np.vstack([x for s in liste for x in (s, ayrac)])
        cv2.imwrite(str(CIKTI / f"_karsilastirma_{kategori}.jpg"), izgara, [cv2.IMWRITE_JPEG_QUALITY, 90])

    print(f"{len(sureler)} görüntü | cihaz: {device} | ortalama {np.mean(sureler):.0f} ms/görüntü -> {CIKTI}")


if __name__ == "__main__":
    main()
