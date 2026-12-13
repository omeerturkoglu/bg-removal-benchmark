"""Görüntü okuma / yazma ve kompozisyon yardımcıları.

Bu dosya yöntemden bağımsızdır; GrabCut, U-Net ve web arayüzü ortak kullanır.

Renk düzeni kuralı:
    * İçeride (OpenCV ile çalışırken) her zaman BGR, uint8, (H, W, 3).
    * Dışarıya verilen görüntüler (sonuçlar) her zaman RGB / RGBA'dır;
      PIL, Gradio, matplotlib ve tarayıcılar bu düzeni bekler.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Optional, Tuple, Union

import cv2
import numpy as np

# Kabul edilen girdi tipleri: dosya yolu, ham dosya baytları (web yüklemesi),
# NumPy dizisi veya PIL.Image (PIL zorunlu bağımlılık değildir).
ImageInput = Union[str, os.PathLike, bytes, bytearray, np.ndarray, Any]

ColorLike = Union[str, Tuple[int, int, int]]

_NAMED_COLORS = {
    "white": (255, 255, 255),
    "beyaz": (255, 255, 255),
    "black": (0, 0, 0),
    "siyah": (0, 0, 0),
    "gray": (128, 128, 128),
    "gri": (128, 128, 128),
}


class ImageReadError(ValueError):
    """Girdi bir görüntü olarak okunamadığında fırlatılır."""


# ---------------------------------------------------------------------------
# Okuma
# ---------------------------------------------------------------------------

def load_image(
    source: ImageInput, color_order: str = "rgb"
) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    """Her türlü girdiyi (BGR görüntü, alfa kanalı) çiftine çevirir.

    Args:
        source: Dosya yolu, dosya baytları, NumPy dizisi veya PIL.Image.
        color_order: Yalnızca NumPy dizisi girdilerinde kullanılır.
            "rgb" (PIL / Gradio / matplotlib) veya "bgr" (cv2.imread).

    Returns:
        bgr: (H, W, 3) uint8, BGR düzeninde.
        alpha: (H, W) uint8 veya girdi şeffaflık içermiyorsa None.
    """
    if isinstance(source, (bytes, bytearray, memoryview)):
        return _decode_bytes(bytes(source))

    if isinstance(source, (str, os.PathLike)):
        path = Path(source)
        if not path.is_file():
            raise ImageReadError(f"Dosya bulunamadı: {path}")
        # cv2.imread Windows'ta Türkçe karakterli yolları okuyamaz;
        # dosyayı bayt olarak okuyup çözmek her yolda çalışır.
        return _decode_bytes(np.fromfile(str(path), dtype=np.uint8).tobytes(), name=str(path))

    if _is_pil_image(source):
        return _from_pil(source)

    if isinstance(source, np.ndarray):
        return _from_array(source, color_order)

    raise ImageReadError(f"Desteklenmeyen girdi tipi: {type(source).__name__}")


def _decode_bytes(data: bytes, name: str = "girdi") -> Tuple[np.ndarray, Optional[np.ndarray]]:
    buf = np.frombuffer(data, dtype=np.uint8)
    if buf.size == 0:
        raise ImageReadError(f"{name} boş.")

    raw = cv2.imdecode(buf, cv2.IMREAD_UNCHANGED)
    if raw is None:
        raise ImageReadError(f"{name} bir görüntü olarak çözülemedi (desteklenen: JPG, PNG, BMP, WEBP, TIFF).")

    if raw.ndim == 3 and raw.shape[2] == 4:
        # Şeffaf PNG / WEBP: alfa kanalını koru.
        raw = _to_uint8(raw)
        return np.ascontiguousarray(raw[:, :, :3]), np.ascontiguousarray(raw[:, :, 3])

    # Alfa yoksa IMREAD_COLOR ile tekrar çöz: bu mod telefon fotoğraflarındaki
    # EXIF yön bilgisini uygular ve gri / 16-bit görüntüleri 8-bit BGR'ye çevirir.
    bgr = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ImageReadError(f"{name} renkli görüntü olarak çözülemedi.")
    return bgr, None


def _is_pil_image(obj: Any) -> bool:
    return hasattr(obj, "mode") and hasattr(obj, "convert") and hasattr(obj, "size")


def _from_pil(img: Any) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    has_alpha = img.mode in ("RGBA", "LA", "PA") or (
        img.mode == "P" and "transparency" in getattr(img, "info", {})
    )
    if has_alpha:
        return _from_array(np.asarray(img.convert("RGBA")), "rgb")
    return _from_array(np.asarray(img.convert("RGB")), "rgb")


def _from_array(arr: np.ndarray, color_order: str) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    order = color_order.lower()
    if order not in ("rgb", "bgr"):
        raise ValueError("color_order 'rgb' veya 'bgr' olmalı.")

    arr = _to_uint8(np.asarray(arr))

    if arr.ndim == 3 and arr.shape[2] == 1:
        arr = arr[:, :, 0]

    if arr.ndim == 2:
        return cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR), None

    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ImageReadError(f"Beklenmeyen dizi şekli: {arr.shape} (beklenen: HxW, HxWx3 veya HxWx4).")

    color = arr[:, :, :3]
    if order == "rgb":
        color = cv2.cvtColor(np.ascontiguousarray(color), cv2.COLOR_RGB2BGR)
    alpha = np.ascontiguousarray(arr[:, :, 3]) if arr.shape[2] == 4 else None
    return np.ascontiguousarray(color), alpha


def _to_uint8(arr: np.ndarray) -> np.ndarray:
    if arr.dtype == np.uint8:
        return arr
    if arr.dtype == np.bool_:
        return arr.astype(np.uint8) * 255
    if arr.dtype == np.uint16:
        return (arr >> 8).astype(np.uint8)
    if np.issubdtype(arr.dtype, np.floating):
        a = arr.astype(np.float32)
        if a.size and float(np.nanmax(a)) <= 1.0:
            a = a * 255.0
        return np.clip(np.nan_to_num(a) + 0.5, 0, 255).astype(np.uint8)
    return np.clip(arr, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# Kompozisyon
# ---------------------------------------------------------------------------

def parse_color(color: ColorLike) -> Tuple[int, int, int]:
    """"white", "#RRGGBB" veya (R, G, B) → (R, G, B)."""
    if isinstance(color, str):
        c = color.strip().lower()
        if c in _NAMED_COLORS:
            return _NAMED_COLORS[c]
        if c.startswith("#") and len(c) == 7:
            return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]
        raise ValueError(f"Renk anlaşılamadı: {color!r} (ör. 'white' veya '#RRGGBB').")
    r, g, b = (int(v) for v in color)
    return r, g, b


def compose_rgba(bgr: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """BGR görüntü + alfa → şeffaf arka planlı RGBA (H, W, 4) uint8."""
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return np.dstack([rgb, alpha.astype(np.uint8)])


def compose_on_color(bgr: np.ndarray, alpha: np.ndarray, color: ColorLike = "white") -> np.ndarray:
    """BGR görüntü + alfa → düz renk arka planlı RGB (H, W, 3) uint8."""
    r, g, b = parse_color(color)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    a = (alpha.astype(np.float32) / 255.0)[:, :, None]
    bg = np.array([r, g, b], dtype=np.float32)
    out = rgb * a + bg * (1.0 - a)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# Yazma
# ---------------------------------------------------------------------------

def encode_image(image: np.ndarray, ext: str = ".png") -> bytes:
    """RGB / RGBA / gri (H, W) görüntüyü dosya baytlarına çevirir (web yanıtı için)."""
    ext = ext if ext.startswith(".") else "." + ext
    ext = ext.lower()
    if image.ndim == 3 and image.shape[2] == 4 and ext in (".jpg", ".jpeg"):
        raise ValueError("JPEG şeffaflığı desteklemez; şeffaf sonuç için .png kullanın.")

    if image.ndim == 2:
        out = image
    elif image.shape[2] == 4:
        out = cv2.cvtColor(image, cv2.COLOR_RGBA2BGRA)
    else:
        out = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    ok, buf = cv2.imencode(ext, out)
    if not ok:
        raise ValueError(f"Görüntü {ext} formatında kodlanamadı.")
    return buf.tobytes()


def save_image(path: Union[str, os.PathLike], image: np.ndarray) -> Path:
    """RGB / RGBA / gri görüntüyü diske yazar. Format uzantıdan anlaşılır."""
    path = Path(path)
    data = encode_image(image, path.suffix or ".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path
