"""Segmentasyon öncesi hazırlık (ön işleme).

GrabCut için neden gerekli?
    * Boyutlandırma: GrabCut her iterasyonda tüm pikseller üzerinde graf kurar;
      12 MP bir telefon fotoğrafında saniyeler / dakikalar sürer. Görüntü uzun
      kenarı ~640 px olacak şekilde küçültülür, maske sonra orijinal boyuta büyütülür.
    * Kenar koruyan yumuşatma (bilateral filtre): Doku ve sensör gürültüsünü
      azaltır, nesne sınırlarını korur. GMM renk modelleri daha temiz öğrenilir.
    * Şeffaf girdi: Girdi zaten şeffaf alanlar içeriyorsa (PNG), bu alanlar
      beyaza düzleştirilir ve "kesin arka plan" olarak işaretlenir.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class PreprocessConfig:
    max_side: Optional[int] = 640       # None / 0 → küçültme yok
    denoise: bool = True                # bilateral filtre açık/kapalı
    denoise_diameter: int = 5
    denoise_sigma_color: float = 40.0
    denoise_sigma_space: float = 40.0
    alpha_bg_threshold: int = 10        # girdi alfası bunun altındaysa kesin arka plan


@dataclass
class PreparedImage:
    work: np.ndarray                    # segmentasyona girecek BGR görüntü (küçültülmüş + yumuşatılmış)
    known_bg: Optional[np.ndarray]      # work boyutunda bool maske (girdinin şeffaf alanları) veya None
    scale: float                        # work boyutu / orijinal boyut (<= 1)
    original_size: Tuple[int, int]      # (H, W)


def resize_max_side(img: np.ndarray, max_side: Optional[int]) -> Tuple[np.ndarray, float]:
    """Uzun kenarı max_side olacak şekilde küçültür (asla büyütmez)."""
    h, w = img.shape[:2]
    if not max_side or max(h, w) <= max_side:
        return img, 1.0
    scale = max_side / float(max(h, w))
    new_size = (max(1, round(w * scale)), max(1, round(h * scale)))
    return cv2.resize(img, new_size, interpolation=cv2.INTER_AREA), scale


def flatten_alpha(bgr: np.ndarray, alpha: np.ndarray, background=(255, 255, 255)) -> np.ndarray:
    """Şeffaf pikselleri düz renge karıştırır; gizli renkler GMM'i bozmasın."""
    a = (alpha.astype(np.float32) / 255.0)[:, :, None]
    bg = np.array(background[::-1], dtype=np.float32)  # RGB → BGR
    out = bgr.astype(np.float32) * a + bg * (1.0 - a)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def prepare_image(
    bgr: np.ndarray,
    alpha: Optional[np.ndarray] = None,
    config: Optional[PreprocessConfig] = None,
) -> PreparedImage:
    cfg = config or PreprocessConfig()
    h, w = bgr.shape[:2]

    img = flatten_alpha(bgr, alpha) if alpha is not None else bgr
    work, scale = resize_max_side(img, cfg.max_side)

    if cfg.denoise:
        work = cv2.bilateralFilter(
            work, cfg.denoise_diameter, cfg.denoise_sigma_color, cfg.denoise_sigma_space
        )

    known_bg = None
    if alpha is not None:
        small_alpha = cv2.resize(alpha, (work.shape[1], work.shape[0]), interpolation=cv2.INTER_NEAREST)
        known_bg = small_alpha < cfg.alpha_bg_threshold
        if not known_bg.any():
            known_bg = None

    return PreparedImage(work=np.ascontiguousarray(work), known_bg=known_bg, scale=scale, original_size=(h, w))
