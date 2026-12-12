# ---- metrics.py: tüm yöntemler için ortak değerlendirme metrikleri ----
# GrabCut, U-Net ve son işlem AYNI fonksiyonlarla ölçülür; sonuçlar ancak böyle karşılaştırılabilir.
# Girdi: numpy maske, 0-255 (uint8) veya 0-1 (float). Gerçek maske yumuşak kenarlı olabilir (bkz. dataset.py).
import time

import numpy as np


# ---- 1. Yardımcı: maskeyi 0-1 aralığına ve ikiliye çevir ----
def to_float(mask):
    mask = np.asarray(mask, dtype=np.float32)
    return mask / 255.0 if mask.max() > 1 else mask          # 0-255 geldiyse 0-1'e indir


def to_binary(mask, threshold=0.5):
    return to_float(mask) > threshold                         # IoU/Dice ikili maske ister


# ---- 2. Metrikler ----
# IoU: örtüşen alan / toplam alan. 1 = birebir aynı, 0 = hiç örtüşme yok.
def iou(pred, gt):
    p, g = to_binary(pred), to_binary(gt)
    union = np.logical_or(p, g).sum()
    if union == 0:
        return 1.0                                            # İkisi de boş: tam uyum say
    return float(np.logical_and(p, g).sum() / union)


# Dice (F1): 2 x örtüşme / (iki alanın toplamı). Küçük nesnelerde IoU'dan daha dengeli.
def dice(pred, gt):
    p, g = to_binary(pred), to_binary(gt)
    total = p.sum() + g.sum()
    if total == 0:
        return 1.0
    return float(2 * np.logical_and(p, g).sum() / total)


# MAE: piksel başına ortalama mutlak hata. İkiliye çevrilmez, yumuşak kenarı da ölçer. 0 = mükemmel.
def mae(pred, gt):
    return float(np.abs(to_float(pred) - to_float(gt)).mean())


# Hepsi bir arada: tek görüntü için sözlük döndürür (tablo yaparken pandas'a direkt verilir)
def evaluate(pred, gt):
    return {"iou": iou(pred, gt), "dice": dice(pred, gt), "mae": mae(pred, gt)}


# ---- 3. Çıkarım süresi ----
# Kullanım:  with Timer() as t: maske = yontem(img)   ->   t.ms
class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.ms = (time.perf_counter() - self.start) * 1000
