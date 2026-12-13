"""Arka plan kaldırma projesi kaynak kodları.

Modüller:
    image_io     Görüntü okuma / yazma, renk dönüşümü, kompozisyon (tüm yöntemler ortak)
    preprocess   Segmentasyon öncesi hazırlık (boyutlandırma, gürültü azaltma)
    postprocess  Maske son işlemi (morfoloji, bileşen temizliği, kenar yumuşatma) — yöntemden bağımsız
    result       Tüm yöntemlerin döndürdüğü ortak sonuç tipi
    grabcut      GrabCut ile uçtan uca arka plan kaldırma
"""
