"""GrabCut ile arka plan kaldırma (klasik yöntem, eğitim gerektirmez).

Akış:
    girdi (yol / bayt / dizi / PIL)
      → image_io.load_image           : BGR + (varsa) alfa
      → preprocess.prepare_image      : küçültme, bilateral filtre, şeffaf alanları kesin arka plan yapma
      → segment                       : cv2.grabCut (dikdörtgen + isteğe bağlı fırça ipuçları)
      → postprocess.refine_mask       : morfoloji, bileşen temizliği, küçük delik doldurma
      → postprocess.upscale_mask      : orijinal çözünürlüğe büyütme
      → postprocess.feather_alpha     : kenar yumuşatma
      → BackgroundRemovalResult       : .rgba / .on_color() / .to_bytes() / .save()

Hızlı kullanım:
    from src.grabcut import remove_background
    sonuc = remove_background("urun.jpg")
    sonuc.save("urun_seffaf.png")

Komut satırı:
    python -m src.grabcut girdi.jpg -o cikti.png
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import cv2
import numpy as np

from .image_io import ImageInput, load_image
from .postprocess import PostprocessConfig, feather_alpha, refine_mask, upscale_mask
from .preprocess import PreprocessConfig, prepare_image
from .result import BackgroundRemovalResult

Rect = Tuple[int, int, int, int]  # (x, y, genişlik, yükseklik) — orijinal görüntü pikselleri

METHOD_NAME = "grabcut"


@dataclass
class GrabCutConfig:
    iterations: int = 5          # GrabCut iterasyon sayısı (genelde 5 yeterli)
    margin: float = 0.05         # otomatik dikdörtgende kenarlardan bırakılacak pay (kenarın %5'i)
    seed: Optional[int] = 0      # GrabCut içindeki k-means rastgele; sabit tohum = tekrarlanabilir sonuç
    preprocess: PreprocessConfig = field(default_factory=PreprocessConfig)
    postprocess: Optional[PostprocessConfig] = field(default_factory=PostprocessConfig)  # None → son işlem kapalı


# ---------------------------------------------------------------------------
# Çekirdek: sadece segmentasyon (ön / son işlem yok)
# ---------------------------------------------------------------------------

def auto_rect(width: int, height: int, margin: float = 0.05) -> Rect:
    """Kenarlardan sabit pay bırakan dikdörtgen. Nesnenin ortada ve kenarlara
    değmediği varsayılır; değiyorsa dışarıda kalan kısmı kesilir."""
    mx = max(1, int(round(width * margin)))
    my = max(1, int(round(height * margin)))
    return mx, my, max(1, width - 2 * mx), max(1, height - 2 * my)


def _clip_rect(rect: Sequence[float], width: int, height: int) -> Rect:
    x, y, w, h = (int(round(v)) for v in rect)
    x = min(max(0, x), width - 1)
    y = min(max(0, y), height - 1)
    w = max(1, min(w, width - x))
    h = max(1, min(h, height - y))
    return x, y, w, h


def segment(
    bgr: np.ndarray,
    rect: Optional[Sequence[float]] = None,
    sure_fg: Optional[np.ndarray] = None,
    sure_bg: Optional[np.ndarray] = None,
    iterations: int = 5,
    margin: float = 0.05,
    seed: Optional[int] = 0,
) -> np.ndarray:
    """Tek bir BGR görüntüde GrabCut çalıştırır.

    Args:
        bgr: (H, W, 3) uint8 BGR görüntü.
        rect: (x, y, w, h). Dışı kesin arka plan, içi muhtemel ön plan. None → auto_rect.
        sure_fg / sure_bg: (H, W) bool maskeler; kullanıcının fırçayla işaretlediği
            kesin ön plan / kesin arka plan pikselleri (isteğe bağlı).

    Returns:
        (H, W) uint8 ikili maske: ön plan = 255, arka plan = 0.
    """
    if bgr.ndim != 3 or bgr.shape[2] != 3 or bgr.dtype != np.uint8:
        raise ValueError("segment() 8-bit, 3 kanallı BGR görüntü bekler.")
    h, w = bgr.shape[:2]
    if min(h, w) < 8:
        raise ValueError(f"Görüntü çok küçük: {w}x{h}.")

    x, y, rw, rh = _clip_rect(rect, w, h) if rect is not None else auto_rect(w, h, margin)

    gc = np.full((h, w), cv2.GC_BGD, dtype=np.uint8)
    gc[y:y + rh, x:x + rw] = cv2.GC_PR_FGD
    if sure_bg is not None:
        gc[sure_bg.astype(bool)] = cv2.GC_BGD
    if sure_fg is not None:
        gc[sure_fg.astype(bool)] = cv2.GC_FGD

    has_bg = np.any((gc == cv2.GC_BGD) | (gc == cv2.GC_PR_BGD))
    has_fg = np.any((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD))
    if not (has_bg and has_fg):
        raise ValueError(
            "GrabCut'ın hem arka plan hem ön plan örneğine ihtiyacı var: dikdörtgen tüm "
            "görüntüyü kaplamamalı veya ipucu maskeleri verilmeli."
        )

    if seed is not None:
        cv2.setRNGSeed(int(seed))
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr, gc, None, bgd_model, fgd_model, int(iterations), cv2.GC_INIT_WITH_MASK)
    except cv2.error as exc:  # ör. ön/arka plan örneği GMM için çok az
        raise RuntimeError(f"GrabCut çalıştırılamadı: {exc}") from exc

    return np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)


# ---------------------------------------------------------------------------
# Uçtan uca: resim al → arka planı silinmiş resim ver
# ---------------------------------------------------------------------------

def _resize_hint(hint: Optional[np.ndarray], size_hw: Tuple[int, int]) -> Optional[np.ndarray]:
    if hint is None:
        return None
    h, w = size_hw
    small = cv2.resize(np.asarray(hint).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
    return small > 0


def remove_background(
    source: ImageInput,
    rect: Optional[Sequence[float]] = None,
    sure_fg: Optional[np.ndarray] = None,
    sure_bg: Optional[np.ndarray] = None,
    config: Optional[GrabCutConfig] = None,
    color_order: str = "rgb",
) -> BackgroundRemovalResult:
    """Bir görüntünün arka planını GrabCut ile kaldırır.

    Args:
        source: Dosya yolu, dosya baytları, NumPy dizisi veya PIL.Image (JPG / PNG ...).
        rect: (x, y, w, h), ORİJİNAL görüntü pikselleri cinsinden. None → otomatik.
        sure_fg / sure_bg: Orijinal boyutta (H, W) bool ipucu maskeleri (isteğe bağlı).
        config: Ayarlar; None → varsayılanlar.
        color_order: Girdi NumPy dizisiyse kanal düzeni ("rgb" veya "bgr").

    Returns:
        BackgroundRemovalResult (bkz. src/result.py).
    """
    cfg = config or GrabCutConfig()
    t0 = time.perf_counter()

    bgr, in_alpha = load_image(source, color_order=color_order)
    prepared = prepare_image(bgr, in_alpha, cfg.preprocess)
    t1 = time.perf_counter()

    wh, ww = prepared.work.shape[:2]
    work_rect = None
    if rect is not None:
        s = prepared.scale
        work_rect = [v * s for v in rect]

    bg_hint = _resize_hint(sure_bg, (wh, ww))
    if prepared.known_bg is not None:
        bg_hint = prepared.known_bg if bg_hint is None else (bg_hint | prepared.known_bg)
    fg_hint = _resize_hint(sure_fg, (wh, ww))

    used_rect = work_rect if work_rect is not None else auto_rect(ww, wh, cfg.margin)
    small_raw = segment(
        prepared.work,
        rect=used_rect,
        sure_fg=fg_hint,
        sure_bg=bg_hint,
        iterations=cfg.iterations,
        seed=cfg.seed,
    )
    t2 = time.perf_counter()

    size = prepared.original_size
    raw_mask = upscale_mask(small_raw, size)
    if cfg.postprocess is not None:
        mask = upscale_mask(refine_mask(small_raw, cfg.postprocess), size)
        alpha = feather_alpha(mask, cfg.postprocess.feather_sigma_ratio)
    else:
        mask = raw_mask
        alpha = raw_mask.copy()

    if in_alpha is not None:
        # Girdide zaten şeffaf olan yerler şeffaf kalır.
        alpha = np.minimum(alpha, in_alpha)
        mask = np.where(in_alpha >= cfg.preprocess.alpha_bg_threshold, mask, 0).astype(np.uint8)
    t3 = time.perf_counter()

    s = prepared.scale
    x, y, w, h = _clip_rect(used_rect, ww, wh)
    orig_rect = tuple(int(round(v / s)) for v in (x, y, w, h))

    return BackgroundRemovalResult(
        method=METHOD_NAME,
        image_bgr=bgr,
        alpha=alpha,
        mask=mask,
        raw_mask=raw_mask,
        timings_ms={
            "preprocess": (t1 - t0) * 1000.0,
            "segmentation": (t2 - t1) * 1000.0,
            "postprocess": (t3 - t2) * 1000.0,
            "total": (t3 - t0) * 1000.0,
        },
        info={
            "rect": orig_rect,
            "work_size": (wh, ww),
            "iterations": cfg.iterations,
            "postprocess": cfg.postprocess is not None,
        },
    )


# ---------------------------------------------------------------------------
# Komut satırı
# ---------------------------------------------------------------------------

_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


def _parse_rect(text: str) -> Rect:
    parts = [int(p) for p in text.replace(" ", "").split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("--rect biçimi: x,y,genislik,yukseklik")
    return parts[0], parts[1], parts[2], parts[3]


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        prog="python -m src.grabcut",
        description="GrabCut ile arka plan kaldırma. Girdi dosya veya klasör olabilir.",
    )
    p.add_argument("input", help="Girdi görüntüsü (jpg/png/...) veya görüntü klasörü")
    p.add_argument("-o", "--output", help="Çıktı dosyası veya klasörü (varsayılan: <ad>_nobg.png)")
    p.add_argument("--bg", default=None, help="Arka plan rengi: white, black, #RRGGBB (verilmezse şeffaf PNG)")
    p.add_argument("--rect", type=_parse_rect, default=None, help="x,y,genislik,yukseklik (orijinal pikseller)")
    p.add_argument("--iterations", type=int, default=5)
    p.add_argument("--margin", type=float, default=0.05)
    p.add_argument("--max-side", type=int, default=640, help="İşleme çözünürlüğü (0 → küçültme yok)")
    p.add_argument("--no-denoise", action="store_true", help="Bilateral filtreyi kapat")
    p.add_argument("--no-postprocess", action="store_true", help="Son işlemi kapat")
    p.add_argument("--save-mask", action="store_true", help="İkili maskeyi de <ad>_mask.png olarak kaydet")
    args = p.parse_args(argv)

    cfg = GrabCutConfig(
        iterations=args.iterations,
        margin=args.margin,
        preprocess=PreprocessConfig(max_side=args.max_side or None, denoise=not args.no_denoise),
        postprocess=None if args.no_postprocess else PostprocessConfig(),
    )

    src = Path(args.input)
    if src.is_dir():
        inputs = sorted(f for f in src.iterdir() if f.suffix.lower() in _IMAGE_EXTS)
        out_dir = Path(args.output) if args.output else src / "grabcut_output"
        targets = [(f, out_dir / f"{f.stem}_nobg.png") for f in inputs]
    else:
        default = src.with_name(f"{src.stem}_nobg.png")
        targets = [(src, Path(args.output) if args.output else default)]

    if args.bg is None:
        targets = [(i, o.with_suffix(".png")) for i, o in targets]

    failures = 0
    for in_path, out_path in targets:
        try:
            res = remove_background(in_path, rect=args.rect, config=cfg)
            res.save(out_path, background=args.bg)
            if args.save_mask:
                res.save_mask(out_path.with_name(f"{in_path.stem}_mask.png"))
            print(f"{in_path.name} → {out_path}  ({res.timings_ms['total']:.0f} ms)")
        except Exception as exc:  # klasör modunda biri bozuksa diğerleri devam etsin
            failures += 1
            print(f"HATA {in_path.name}: {exc}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
