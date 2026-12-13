"""Maske son işlemi — yöntemden bağımsız (GrabCut ve U-Net maskelerine aynen uygulanır).

Girdi / çıktı: (H, W) uint8 ikili maske, ön plan = 255, arka plan = 0.

Adımlar (refine_mask):
    1. Morfolojik açma   → maskenin dışındaki küçük gürültü noktalarını siler.
    2. Morfolojik kapama → kenardaki küçük çentikleri / boşlukları kapatır.
    3. Bileşen temizliği → en büyük bağlı bileşeni ve ona yakın büyüklükteki
                           bileşenleri tutar (birden fazla nesne olabilir), ufak
                           kopuk parçaları atar.
    4. Delik doldurma    → nesnenin içindeki KÜÇÜK delikleri doldurur. Büyük delikler
                           (ör. çanta sapının içi, fincan kulpu) gerçek arka plan
                           olabileceği için bırakılır.

Ardından:
    upscale_mask → küçük çözünürlükte üretilen maskeyi orijinal boyuta pürüzsüz büyütür.
    feather_alpha → kenarı birkaç piksel yumuşatarak doğal görünen yarı saydam alfa üretir.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class PostprocessConfig:
    open_ratio: float = 0.005          # açma çekirdeği = kısa kenar * oran (640 px → 3 px)
    close_ratio: float = 0.012         # kapama çekirdeği (640 px → 7 px)
    min_component_ratio: float = 0.15  # en büyük bileşenin bu oranından küçük parçalar silinir
    max_hole_ratio: float = 0.01       # ön plan alanının bu oranından küçük delikler doldurulur
    feather_sigma_ratio: float = 0.0015  # kenar yumuşatma sigması = kısa kenar * oran; 0 → kapalı


def _odd_kernel(shape: Tuple[int, int], ratio: float) -> Optional[np.ndarray]:
    size = int(round(min(shape) * ratio))
    if size < 2:
        return None
    size += 1 - size % 2  # tek sayı yap
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))


def binarize(mask: np.ndarray, threshold: int = 127) -> np.ndarray:
    """Herhangi bir maskeyi (0-255 olasılık, bool, 0/1) 0/255 ikili maskeye çevirir."""
    m = np.asarray(mask)
    if m.dtype == np.bool_:
        return m.astype(np.uint8) * 255
    if np.issubdtype(m.dtype, np.floating) and m.size and float(m.max()) <= 1.0:
        m = m * 255.0
    return np.where(m > threshold, 255, 0).astype(np.uint8)


def keep_main_components(mask: np.ndarray, min_ratio: float) -> np.ndarray:
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 2:  # arka plan + en fazla 1 bileşen
        return mask
    areas = stats[1:, cv2.CC_STAT_AREA]
    keep = np.flatnonzero(areas >= areas.max() * min_ratio) + 1
    return np.where(np.isin(labels, keep), 255, 0).astype(np.uint8)


def fill_small_holes(mask: np.ndarray, max_ratio: float) -> np.ndarray:
    fg_area = int(np.count_nonzero(mask))
    if fg_area == 0 or max_ratio <= 0:
        return mask
    inv = cv2.bitwise_not(mask)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    h, w = mask.shape
    out = mask.copy()
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        touches_border = x == 0 or y == 0 or x + bw == w or y + bh == h
        if not touches_border and area <= fg_area * max_ratio:
            out[labels == i] = 255
    return out


def refine_mask(mask: np.ndarray, config: Optional[PostprocessConfig] = None) -> np.ndarray:
    """Ham maskeyi temizler. Çıktı: 0/255 ikili maske, girdiyle aynı boyut."""
    cfg = config or PostprocessConfig()
    m = binarize(mask)
    if not m.any():
        return m

    k_open = _odd_kernel(m.shape, cfg.open_ratio)
    if k_open is not None:
        opened = cv2.morphologyEx(m, cv2.MORPH_OPEN, k_open)
        if opened.any():  # çok ince nesneyi tamamen silme
            m = opened

    k_close = _odd_kernel(m.shape, cfg.close_ratio)
    if k_close is not None:
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k_close)

    m = keep_main_components(m, cfg.min_component_ratio)
    m = fill_small_holes(m, cfg.max_hole_ratio)
    return m


def upscale_mask(mask: np.ndarray, size_hw: Tuple[int, int]) -> np.ndarray:
    """İkili maskeyi (H, W) boyutuna büyütür; doğrusal interpolasyon + eşik ile
    en yakın komşu büyütmenin merdiven görüntüsünü engeller."""
    h, w = size_hw
    if mask.shape[:2] == (h, w):
        return mask
    big = cv2.resize(mask, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.where(big >= 128, 255, 0).astype(np.uint8)


def feather_alpha(mask: np.ndarray, sigma_ratio: float = 0.0015) -> np.ndarray:
    """İkili maskeden kenarı yumuşatılmış alfa kanalı (0-255) üretir."""
    if sigma_ratio <= 0 or not mask.any():
        return mask.copy()
    sigma = max(0.6, min(mask.shape[:2]) * sigma_ratio)
    return cv2.GaussianBlur(mask, (0, 0), sigmaX=sigma, sigmaY=sigma)
