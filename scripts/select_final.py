# ---- select_final.py: adaylardan seçilen 60 fotoğrafı test setine taşı ----
# Adaylar (candidates/) içinden kategori başına 10 fotoğraf -> images/<kategori>_NN.jpg
# kaynaklar.csv: her test görselinin kaynağı, lisansı ve zorluk notu (rapor kaynakçası + hata analizi için)
# Kullanım: python scripts/select_final.py
import csv
import shutil
from pathlib import Path

ADAY = Path("data/ecommerce_test/candidates")
HEDEF = Path("data/ecommerce_test/images")

# ---- 1. Seçim: (aday no, zorluk, not) ----
# Zorluk: kolay = sade/düz arka plan, orta = dokulu arka plan / gölge, zor = benzer renk, şeffaf, yansıma, ince detay
SECIM = {
    "ayakkabi": [(31, "kolay", "kırmızı ayakkabı, beyaz zemin"), (42, "kolay", "bot + fırça, beyaz zemin"),
                 (56, "kolay", "çizme, beyaz zemin"), (21, "orta", "bisiklet ayakkabısı, asfalt"),
                 (14, "orta", "beyaz spor ayakkabı, ahşap zemin, bağcık"), (48, "orta", "eski botlar, ahşap"),
                 (32, "zor", "siyah rugan, koyu zemin"), (34, "zor", "siyah ayakkabı, siyah kutu"),
                 (38, "zor", "siyah bot, siyah zemin"), (40, "zor", "kırmızı ayakkabı, kırmızı halı")],
    "canta": [(11, "kolay", "desenli clutch, beyaz zemin"), (31, "kolay", "kahverengi tote, beyaz zemin"),
              (3, "orta", "siyah çanta, gri duvar, askı"), (4, "orta", "kırmızı çanta, gri duvar"),
              (15, "orta", "turuncu sırt çantası, yeşil zemin"), (33, "orta", "örgü çanta, buruşuk kumaş"),
              (40, "orta", "deri valiz, pencere önü"), (53, "orta", "renkli çanta, turkuaz zemin"),
              (14, "zor", "vitrinde kırmızı çanta, yansıma"), (43, "zor", "kahverengi çanta, koyu zemin")],
    "saat_taki": [(7, "kolay", "saat, beyaz zemin (8 ile çift)"), (17, "kolay", "saat, beyaz zemin (18 ile çift)"),
                  (8, "orta", "aynı saat, siyah zemin (7 ile çift)"), (18, "orta", "aynı saat, siyah zemin (17 ile çift)"),
                  (2, "orta", "saat, kırmızı kutuda"), (10, "orta", "metal kordonlu LED saat"),
                  (16, "zor", "altın saat, şeffaf stand"), (20, "zor", "kolye, siyah büst, ince zincir"),
                  (24, "zor", "ince kolye, pembe zemin"), (27, "zor", "ince kolye, bej zemin")],
    "kozmetik": [(5, "kolay", "parfüm şişesi, beyaz zemin"), (8, "kolay", "iki parfüm şişesi, beyaz zemin"),
                 (29, "kolay", "parfüm kutusu, beyaz zemin"), (7, "orta", "süslü parfüm, koyu fon"),
                 (14, "orta", "mavi parfüm, gün batımı"), (26, "orta", "sarı cam parfüm"),
                 (11, "zor", "kırmızı şişe, turuncu zemin (benzer renk)"), (13, "zor", "şeffaf cam şişe, gri zemin"),
                 (23, "zor", "yansıtıcı metal şişe"), (24, "zor", "şeffaf cam şişe, parlak pencere")],
    "elektronik": [(31, "kolay", "mouse, beyaz zemin"), (35, "kolay", "kablolu mouse, beyaz zemin"),
                   (3, "orta", "kulaklık, bej zemin"), (5, "orta", "kulaklık, masa"),
                   (9, "orta", "kulaklık, beyaz masa koyu fon"), (58, "orta", "telefon, ahşap masa"),
                   (6, "zor", "kulaklık, ince kablo"), (32, "zor", "siyah mouse, koyu zemin"),
                   (45, "zor", "beyaz mouse, beyaz zemin"), (50, "zor", "siyah telefon, siyah zemin")],
    "giyim": [(51, "kolay", "deri ceket, beyaz zemin"), (52, "kolay", "hırka, beyaz zemin"),
              (19, "kolay", "şapka, manken başı"), (22, "orta", "bere, açık zemin"),
              (26, "orta", "kamuflaj şapka, kareyi dolduruyor"), (37, "orta", "kazak, askıda"),
              (48, "orta", "siyah elbise, askıda"), (56, "orta", "ceket, askıda"),
              (29, "zor", "şapka, elde, koyu zemin"), (44, "zor", "pembe palto, pembe duvar")],
}


# ---- 2. Kopyala + kaynak satırını aktar ----
def main():
    adaylar = {r["dosya"]: r for r in csv.DictReader(open(ADAY / "adaylar.csv", encoding="utf-8"))}
    HEDEF.mkdir(parents=True, exist_ok=True)
    satirlar = []
    for kategori, liste in SECIM.items():
        for i, (no, zorluk, not_) in enumerate(liste, 1):
            kaynak = f"{kategori}_c{no:02d}.jpg"
            yeni = f"{kategori}_{i:02d}.jpg"
            shutil.copy2(ADAY / kategori / kaynak, HEDEF / yeni)
            a = adaylar[kaynak]
            satirlar.append({"dosya": yeni, "kategori": kategori, "zorluk": zorluk, "not": not_,
                             "aday": kaynak, "baslik": a["baslik"], "creator": a["creator"],
                             "license": a["license"], "license_url": a["license_url"],
                             "landing_url": a["landing_url"], "attribution": a["attribution"]})
    with open(HEDEF.parent / "kaynaklar.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        w.writeheader()
        w.writerows(satirlar)
    print(len(satirlar), "görüntü ->", HEDEF)                     # 60 olmalı


if __name__ == "__main__":
    main()
