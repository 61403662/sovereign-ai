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
BRAND = "主权 AI 专题"
PAD_X = 48
PAD_BR = 40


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


def _iridescent_fill(w: int, h: int, phase: float = 0.0, *, vivid: bool = True) -> Image.Image:
    """Bright neon holo — tuned for dark photo backgrounds."""
    grad = Image.new("RGBA", (w, h))
    px = grad.load()
    lift = 0.42 if vivid else 0.28
    for j in range(h):
        for i in range(w):
            u = i / max(w - 1, 1)
            v = j / max(h - 1, 1)
            t = (u * 0.55 + v * 0.25 + phase + math.sin(i * 0.07 + j * 0.05) * 0.05) % 1.0
            r, g, b = colorsys.hsv_to_rgb(0.48 + t * 0.82, 0.55 if vivid else 0.72, 1.0)
            shimmer = 0.22 * (1 + math.sin(i * 0.14 - j * 0.09))
            r = min(1.0, lift + (1 - lift) * r + shimmer)
            g = min(1.0, lift + (1 - lift) * g + shimmer * 0.9)
            b = min(1.0, lift + (1 - lift) * b + shimmer * 1.15)
            px[i, j] = (int(r * 255), int(g * 255), int(b * 255), 255)
    return grad


def _text_bbox_on(base: Image.Image, xy: tuple[int, int], text: str, font: ImageFont.FreeTypeFont):
    return ImageDraw.Draw(base).textbbox(xy, text, font=font)


def _paste_frost_panel(base: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=(12, 18, 32, 168))
    pd.rounded_rectangle((x0, y0, x1, y1), radius=18, outline=(255, 255, 255, 110), width=2)
    inner = (x0 + 2, y0 + 2, x1 - 2, y1 - 2)
    pd.rounded_rectangle(inner, radius=16, outline=(120, 220, 255, 75), width=1)
    base.alpha_composite(panel)


def _paste_iridescent_text(
    base: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    *,
    phase: float = 0.0,
    white_stroke: int = 4,
    glow_radius: int = 6,
) -> int:
    """Holo fill + thick white rim + colored outer glow (readable on black)."""
    probe = ImageDraw.Draw(base)
    bbox = probe.textbbox(xy, text, font=font)
    pad = glow_radius + white_stroke + 8
    left, top, right, bottom = bbox
    tw, th = right - left + pad * 2, bottom - top + pad * 2
    ox, oy = left - pad, top - pad
    lx, ly = xy[0] - ox, xy[1] - oy

    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).text((lx, ly), text, font=font, fill=255)

    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)

    for r in range(glow_radius, 0, -1):
        alpha = int(28 + 14 * (glow_radius - r))
        color = (80, 220, 255, alpha) if r % 2 else (255, 120, 230, alpha)
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if dx * dx + dy * dy > r * r:
                    continue
                ld.text((lx + dx, ly + dy), text, font=font, fill=color)

    for dx in range(-white_stroke, white_stroke + 1):
        for dy in range(-white_stroke, white_stroke + 1):
            if dx * dx + dy * dy > white_stroke * white_stroke + 1:
                continue
            ld.text((lx + dx, ly + dy), text, font=font, fill=(255, 255, 255, 245))

    holo = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    fill = _iridescent_fill(tw, th, phase=phase, vivid=True)
    holo.paste(fill, mask=mask)
    layer.alpha_composite(holo)
    white_core = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    wc = Image.new("RGBA", (tw, th), (255, 255, 255, 55))
    white_core.paste(wc, mask=mask)
    layer.alpha_composite(white_core)

    base.alpha_composite(layer, (ox, oy))
    return th


def _paste_white_text(
    base: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    *,
    stroke: int = 2,
) -> None:
    d = ImageDraw.Draw(base)
    x, y = xy
    if stroke:
        for dx in range(-stroke, stroke + 1):
            for dy in range(-stroke, stroke + 1):
                if dx * dx + dy * dy > stroke * stroke + 1:
                    continue
                d.text((x + dx, y + dy), text, font=font, fill=(0, 0, 0, 160))
    d.text((x, y), text, font=font, fill=(255, 255, 255, 255))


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

    ft = _font(48, bold=True)
    fs = _font(30, bold=True)
    fm = _font(21, bold=True)

    y_title = 36
    title_bbox = _text_bbox_on(base, (PAD_X, y_title), TITLE, ft)
    sub_y = y_title + (title_bbox[3] - title_bbox[1]) + 14
    sub_bbox = _text_bbox_on(base, (PAD_X, sub_y), SUB, fs)

    panel_x0 = min(PAD_X, title_bbox[0], sub_bbox[0]) - 22
    panel_y0 = title_bbox[1] - 16
    panel_x1 = max(title_bbox[2], sub_bbox[2]) + 28
    panel_y1 = sub_bbox[3] + 20
    panel_x0 = max(12, panel_x0)
    panel_x1 = min(W - 12, max(panel_x1, panel_x0 + 320))
    _paste_frost_panel(base, (panel_x0, panel_y0, panel_x1, panel_y1))

    _paste_white_text(base, (PAD_X, y_title), TITLE, ft, stroke=2)
    _paste_white_text(base, (PAD_X, sub_y), SUB, fs, stroke=2)

    d = ImageDraw.Draw(base)
    brand_bbox = d.textbbox((0, 0), BRAND, font=fm)
    bw, bh = brand_bbox[2] - brand_bbox[0], brand_bbox[3] - brand_bbox[1]
    bx = W - PAD_BR - bw
    by = H - PAD_BR - bh
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1)):
        d.text((bx + dx, by + dy), BRAND, font=fm, fill=(0, 0, 0, 200))
    d.text((bx, by), BRAND, font=fm, fill=(255, 248, 210, 255))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT} from {src}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())