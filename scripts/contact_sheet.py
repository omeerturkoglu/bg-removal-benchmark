# ---- contact_sheet.py: her kategori için numaralı küçük resim ızgarası ----
# 30 adayı tek tek açmak yerine tek bir PNG'de yan yana görüp eleme yapmak için.
# Çıktı: data/ecommerce_test/candidates/_sheet_<kategori>.png
# Kullanım: python scripts/contact_sheet.py
from pathlib import Path

import cv2
import numpy as np

KLASOR = Path("data/ecommerce_test/candidates")
HUCRE = 220          # Her küçük resmin kare boyutu (px)
SUTUN = 6


# Görüntüyü oranını bozmadan kareye sığdır, kenarları gri doldur, altına numarayı yaz
def kucuk_resim(yol):
    img = cv2.imread(str(yol))
    h, w = img.shape[:2]
    s = (HUCRE - 30) / max(h, w)
    img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    kare = np.full((HUCRE, HUCRE, 3), 235, np.uint8)
    y, x = (HUCRE - 30 - img.shape[0]) // 2, (HUCRE - img.shape[1]) // 2
    kare[y:y + img.shape[0], x:x + img.shape[1]] = img
    numara = yol.stem.split("_c")[-1]                              # "ayakkabi_c07" -> "07"
    cv2.putText(kare, numara, (HUCRE // 2 - 14, HUCRE - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    return kare


for kategori in sorted(p for p in KLASOR.iterdir() if p.is_dir()):
    dosyalar = sorted(kategori.glob("*.jpg"))
    if not dosyalar:
        continue
    hucreler = [kucuk_resim(p) for p in dosyalar]
    while len(hucreler) % SUTUN:                                   # Son satırı boş hücreyle tamamla
        hucreler.append(np.full((HUCRE, HUCRE, 3), 255, np.uint8))
    satirlar = [np.hstack(hucreler[i:i + SUTUN]) for i in range(0, len(hucreler), SUTUN)]
    cikti = KLASOR / f"_sheet_{kategori.name}.png"
    cv2.imwrite(str(cikti), np.vstack(satirlar))
    print(cikti, len(dosyalar), "görüntü")
