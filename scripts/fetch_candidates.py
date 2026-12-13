# ---- fetch_candidates.py: e-ticaret test seti için aday fotoğrafları indir ----
# Kaynak: Openverse (Creative Commons görselleri, API anahtarı gerekmez). Sadece ticari kullanıma ve
# değiştirmeye izin veren lisanslar alınır (maske çıkarmak "değiştirme" sayılır).
# Çıktı: data/ecommerce_test/candidates/<kategori>/<kategori>_cNN.jpg + adaylar.csv (kaynak / lisans)
# Kullanım: python scripts/fetch_candidates.py                -> tüm kategoriler, ilk tur
#           python scripts/fetch_candidates.py --ek-tur       -> zayıf kategoriler için ek tur (adaylara eklenir)
#           python scripts/fetch_candidates.py --ek-tur elektronik  -> ek tur sadece verilen kategoriler için
import sys
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import cv2
import numpy as np

API = "https://api.openverse.org/v1/images/"
OUT = Path("data/ecommerce_test/candidates")
HEADERS = {"User-Agent": "bg-removal-student-project/1.0"}   # Genel isim, kişisel bilgi yok
HEDEF = 30                     # Kategori başına aday sayısı
MIN_KENAR = 400                # En kısa kenar (px); küçük görseller test için işe yaramaz

# ---- 1. Kategoriler ve arama terimleri ----
KATEGORILER = {
    "ayakkabi": ["sneaker", "shoe product"],
    "canta": ["handbag", "backpack"],
    "saat_taki": ["wristwatch", "necklace"],
    "kozmetik": ["perfume bottle", "cosmetic jar"],
    "elektronik": ["headphones", "smartphone", "computer mouse"],
    "giyim": ["t-shirt", "cap hat"],
}

# ---- 1.1 Ek tur: ilk turda insan/afiş ağırlıklı çıkan kategoriler için ürün odaklı terimler ----
EK_TUR = {
    "ayakkabi": ["leather shoes", "boots", "shoe white background", "sandals", "high heels"],
    "canta": ["leather bag", "purse", "suitcase"],
    "giyim": ["sweater", "jacket hanger", "folded shirt", "dress hanger", "baseball cap", "jeans"],
    "elektronik": ["computer mouse", "smartphone on table", "camera", "game controller", "keyboard"],
}


# ---- 2. Yardımcılar ----
def get(url, timeout=30):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ara(sorgu, sayfa):
    params = {"q": sorgu, "license_type": "commercial,modification",
              "page_size": 20, "page": sayfa, "mature": "false"}
    return json.loads(get(API + "?" + urllib.parse.urlencode(params)))["results"]


# İndirilen baytı gerçekten görüntü mü diye çöz (HTML hata sayfası vb. elenir), JPG olarak kaydet
def indir_kaydet(url, yol):
    img = cv2.imdecode(np.frombuffer(get(url), np.uint8), cv2.IMREAD_COLOR)
    if img is None or min(img.shape[:2]) < MIN_KENAR:
        return False
    return cv2.imwrite(str(yol), img, [cv2.IMWRITE_JPEG_QUALITY, 95])


# ---- 3. Ana döngü: her kategori için terimler arasında sırayla, HEDEF'e ulaşana kadar ----
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ek_tur = "--ek-tur" in sys.argv
    csv_yol = OUT / "adaylar.csv"
    # Ek turda önceki adaylar korunur: aynı görsel (landing_url) tekrar inmez, numara kaldığı yerden devam eder
    eski = list(csv.DictReader(open(csv_yol, encoding="utf-8"))) if ek_tur and csv_yol.exists() else []
    gorulen_url = {r["landing_url"] for r in eski}
    satirlar, gorulen = [], set()
    secim = [a for a in sys.argv[1:] if not a.startswith("--")]      # Kategori adı verildiyse sadece onlar
    tur = EK_TUR if ek_tur else KATEGORILER
    tur = {k: v for k, v in tur.items() if not secim or k in secim}
    for kategori, sorgular in tur.items():
        klasor = OUT / kategori
        klasor.mkdir(exist_ok=True)
        baslangic = len(list(klasor.glob("*.jpg")))
        n = baslangic
        hedef = baslangic + HEDEF
        for sayfa in range(1, 4):                                  # En fazla 3 sayfa / terim
            for sorgu in sorgular:
                if n >= hedef:
                    break
                try:
                    sonuclar = ara(sorgu, sayfa)
                except Exception as e:
                    print(f"  ! arama hatası ({sorgu}, s{sayfa}): {e}")
                    continue
                time.sleep(1)                                      # Anonim istek sınırına takılmamak için
                for r in sonuclar:
                    if n >= hedef:
                        break
                    if r["id"] in gorulen or r.get("foreign_landing_url") in gorulen_url:
                        continue
                    gorulen.add(r["id"])
                    if r.get("width") and r.get("height") and min(r["width"], r["height"]) < MIN_KENAR:
                        continue
                    dosya = klasor / f"{kategori}_c{n + 1:02d}.jpg"
                    try:
                        ok = indir_kaydet(r["url"], dosya)
                    except Exception:
                        ok = False
                    if not ok:
                        continue
                    n += 1
                    satirlar.append({"dosya": dosya.name, "kategori": kategori, "sorgu": sorgu,
                                     "baslik": r.get("title"), "creator": r.get("creator"),
                                     "license": f"{r['license']} {r.get('license_version') or ''}".strip(),
                                     "license_url": r.get("license_url"),
                                     "landing_url": r.get("foreign_landing_url"),
                                     "attribution": r.get("attribution")})
        print(f"{kategori:12s}: {n - baslangic} yeni aday (toplam {n})")   # Her turda ~30 olmalı

    # ---- 4. Kaynak / lisans kaydı ----
    with open(csv_yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        w.writeheader()
        w.writerows(eski + satirlar)
    print("Bu tur:", len(satirlar), "| adaylar.csv toplam:", len(eski) + len(satirlar))


if __name__ == "__main__":
    main()
