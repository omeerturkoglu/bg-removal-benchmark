"""Tüm yöntemlerin (GrabCut, U-Net, rembg ...) döndürdüğü ortak sonuç tipi.

Web sitesi / arayüz yalnızca bu tipi tanır; hangi yöntemin çalıştığını bilmesine
gerek yoktur. U-Net tarafı da aynı tipi döndürürse karşılaştırma ekranı tek kodla çalışır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import numpy as np

from .image_io import ColorLike, compose_on_color, compose_rgba, encode_image, save_image


@dataclass
class BackgroundRemovalResult:
    method: str                          # "grabcut", "unet", ...
    image_bgr: np.ndarray                # orijinal görüntü, (H, W, 3) BGR uint8
    alpha: np.ndarray                    # kenarı yumuşatılmış alfa, (H, W) uint8 0-255
    mask: np.ndarray                     # son ikili maske, (H, W) uint8 0/255 → metrikler bununla
    raw_mask: np.ndarray                 # son işlem ÖNCESİ ikili maske (önce/sonra karşılaştırması)
    timings_ms: Dict[str, float] = field(default_factory=dict)
    info: Dict[str, object] = field(default_factory=dict)  # ör. kullanılan dikdörtgen

    @property
    def size(self) -> Tuple[int, int]:
        """(H, W)"""
        return self.image_bgr.shape[0], self.image_bgr.shape[1]

    @property
    def rgba(self) -> np.ndarray:
        """Şeffaf arka planlı sonuç, (H, W, 4) RGBA uint8."""
        return compose_rgba(self.image_bgr, self.alpha)

    def on_color(self, color: ColorLike = "white") -> np.ndarray:
        """Düz renk arka planlı sonuç, (H, W, 3) RGB uint8."""
        return compose_on_color(self.image_bgr, self.alpha, color)

    def output(self, background: Optional[ColorLike] = None) -> np.ndarray:
        """background None ise RGBA (şeffaf), değilse o renkte RGB döndürür."""
        return self.rgba if background is None else self.on_color(background)

    def to_bytes(self, background: Optional[ColorLike] = None, ext: str = ".png") -> bytes:
        """Sonucu dosya baytı olarak verir (web yanıtı / indirme için)."""
        return encode_image(self.output(background), ext)

    def save(self, path: Union[str, Path], background: Optional[ColorLike] = None) -> Path:
        """Sonucu diske yazar. Şeffaf sonuç için .png kullanın."""
        return save_image(path, self.output(background))

    def save_mask(self, path: Union[str, Path], raw: bool = False) -> Path:
        """İkili maskeyi PNG olarak yazar (metrik hesabı / rapor için)."""
        return save_image(path, self.raw_mask if raw else self.mask)
