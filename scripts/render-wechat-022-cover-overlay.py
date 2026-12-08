"""Overlay WeChat cover title on a real photo (e.g. Jensen Huang Senate hearing).

Usage (repo root):
  python scripts/render-wechat-022-cover-overlay.py
  python scripts/render-wechat-022-cover-overlay.py path/to/photo.jpg

Default source path:
  assets/source/jensen-huang-senate-2026.jpg
  or ...-cropped.jpg

Output:
  assets/sovereign-ai-022-cover-v1.jpg  (1200x512, then run prepare-wechat-images.py 022)

Photo: use Wikimedia Commons CC-licensed hearing images; credit in wechat-022 production md.
"""

from __future__ import annotations

import colorsys
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "assets" / "source"
DEFAULTS = (
    SRC_DIR / "jensen-huang-senate-2026.jpg",
    SRC_DIR / "jensen-huang-senate-2026-cropped.jpg",
)
OUT = ROOT / "assets" / "sovereign-ai-022-cover-v1.jpg"
W, H = 1200, 512

TITLE = "开放权重与本机 AI"
SUB = "从产业链看「黄仁勋国会听证」"
TAG = "主权 AI 专题 · 读书笔记"
PAD_X = 48


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    import os

    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    bases = (
        Path(windir) / "Fonts",
        Path("/mnt/c/Windows/Fonts"),
        Path("/usr/share/fonts/truetype"),
    )
    for base in bases:
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc (Windows Fonts or install Noto CJK)")


def _pick_source(argv: list[str]) -> Path:
    if len(argv) > 1:
        p = Path(argv[1]).expanduser()
        if p.is_file():
            return p
        raise SystemExit(f"Not found: {p}")
    for p in DEFAULTS:
        if p.is_file():
            return p
    raise SystemExit(
        "No source photo. Save a hearing image to:\n"
        f"  {DEFAULTS[0]}\n"
        "See assets/source/README-wikimedia-hearing-photo.md"
    )


def _top_readability_overlay() -> Image.Image:
    """Darken upper band so top-left titles stay readable."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    band = int(H * 0.52)
    for y in range(band):
        t = 1.0 - y / band
        od.line([(0, y), (W, y)], fill=(0, 0, 0, int(155 * t**0.85)))
    return overlay


def _iridescent_fill(w: int, h: int, phase: float = 0.0) -> Image.Image:
    grad = Image.new("RGBA", (w, h))
    px = grad.load()
    for j in range(h):
        for i in range(w):
            u = i / max(w - 1, 1)
            v = j / max(h - 1, 1)
            t = (u * 0.62 + v * 0.28 + phase + math.sin(i * 0.06 + j * 0.04) * 0.04) % 1.0
            r, g, b = colorsys.hsv_to_rgb(0.52 + t * 0.78, 0.72, 1.0)
            shimmer = 0.12 * (1 + math.sin(i * 0.11 - j * 0.07))
            r = min(1.0, r + shimmer)
            g = min(1.0, g + shimmer * 0.85)
            b = min(1.0, b + shimmer * 1.1)
            px[i, j] = (int(r * 255), int(g * 255), int(b * 255), 255)
    return grad


def _paste_iridescent_text(
    base: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    *,
    phase: float = 0.0,
    stroke: int = 2,
) -> int:
    """Draw holo gradient text; return pixel height used (including pad)."""
    probe = ImageDraw.Draw(base)
    bbox = probe.textbbox(xy, text, font=font)
    pad = stroke + 5
    left, top, right, bottom = bbox
    tw, th = right - left + pad * 2, bottom - top + pad * 2
    ox, oy = left - pad, top - pad
    lx, ly = xy[0] - ox, xy[1] - oy

    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).text((lx, ly), text, font=font, fill=255)

    if stroke:
        shadow = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        for dx in (-stroke, 0, stroke):
            for dy in (-stroke, 0, stroke):
                if dx == 0 and dy == 0:
                    continue
                sd.text((lx + dx, ly + dy), text, font=font, fill=(0, 0, 0, 200))
        base.alpha_composite(shadow, (ox, oy))

    holo = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    fill = _iridescent_fill(tw, th, phase=phase)
    holo.paste(fill, mask=mask)
    base.alpha_composite(holo, (ox, oy))
    return th


def main() -> int:
    src = _pick_source(sys.argv)
    im = Image.open(src).convert("RGB")
    # cover crop: center, 1200:512 aspect
    target_ar = W / H
    w, h = im.size
    ar = w / h
    if ar > target_ar:
        new_w = int(h * target_ar)
        x0 = (w - new_w) // 2
        im = im.crop((x0, 0, x0 + new_w, h))
    else:
        new_h = int(w / target_ar)
        y0 = (h - new_h) // 2
        im = im.crop((0, y0, w, y0 + new_h))
    im = im.resize((W, H), Image.LANCZOS)

    base = im.convert("RGBA")
    base = Image.alpha_composite(base, _top_readability_overlay())
    d = ImageDraw.Draw(base)

    ft = _font(46, bold=True)
    fs = _font(28, bold=True)
    fm = _font(20)

    y = 38
    d.text((PAD_X, y), TAG, font=fm, fill=(170, 225, 245, 230))
    y += 34
    title_h = _paste_iridescent_text(base, (PAD_X, y), TITLE, ft, phase=0.05, stroke=2)
    y += title_h + 6
    _paste_iridescent_text(base, (PAD_X, y), SUB, fs, phase=0.42, stroke=2)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT} from {src}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())