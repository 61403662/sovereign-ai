"""WeChat cover · 024 — bright scene; title top-left, series tag bottom-left only."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from wechat024_cover_layout import (
    FS_SERIES,
    FS_TITLE1,
    FS_TITLE2,
    H,
    SERIES_TAG,
    TITLE_LINE1,
    TITLE_LINE2,
    W,
)
from wechat024_cover_scene import draw_datacenter_scene

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-cover-v1.jpg"
BG = ROOT / "assets" / "sovereign-ai-024-cover-bg.jpg"

WHITE = (255, 255, 255)
NAVY = (16, 48, 96)
ORANGE = (255, 158, 48)
SERIES = (200, 228, 255)


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _shadow_text(
    d: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font,
    fill,
    *,
    offset: int = 2,
    shadow: tuple[int, int, int] = (8, 24, 55),
) -> None:
    x, y = xy
    d.text((x + offset, y + offset), text, font=font, fill=shadow)
    d.text((x, y), text, font=font, fill=fill)


def _title_fade_left(im: Image.Image) -> None:
    w, h = im.size
    fade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(fade)
    width = int(w * 0.40)
    for x in range(width):
        t = 1 - x / width
        a = int(165 * t**1.25)
        d.line((x, 0, x, h), fill=(12, 40, 78, a))
    im.paste(fade, mask=fade.split()[3])


def _fit_cover(img: Image.Image, tw: int, th: int, *, focal_y: float = 0.46) -> Image.Image:
    """Center crop to aspect ratio, then resize (avoids stretching; trims baked-in top/bottom text)."""
    sw, sh = img.size
    target_ar = tw / th
    src_ar = sw / sh
    if src_ar >= target_ar:
        new_w = int(sh * target_ar)
        x0 = (sw - new_w) // 2
        img = img.crop((x0, 0, x0 + new_w, sh))
    else:
        new_h = int(sw / target_ar)
        y0 = int((sh - new_h) * focal_y)
        y0 = max(0, min(y0, sh - new_h))
        img = img.crop((0, y0, sw, y0 + new_h))
    return img.resize((tw, th), Image.LANCZOS)


def _load_background() -> Image.Image:
    if BG.is_file():
        bg = Image.open(BG).convert("RGB")
        return _fit_cover(bg, W, H)
    im = Image.new("RGB", (W, H), (230, 240, 252))
    draw_datacenter_scene(im)
    return im


def main() -> int:
    im = _load_background()
    _title_fade_left(im)
    d = ImageDraw.Draw(im)

    f1 = _font(FS_TITLE1)
    f2 = _font(FS_TITLE2)
    fs = _font(FS_SERIES)

    # 左上：题目（双层便于手机读）
    tx, ty = 44, 36
    _shadow_text(d, (tx, ty), TITLE_LINE1, f1, WHITE, shadow=(0, 40, 90))
    _shadow_text(d, (tx, ty + 62), TITLE_LINE2, f2, ORANGE, shadow=(60, 30, 0))

    # 右下：专题篇标注
    bb = d.textbbox((0, 0), SERIES_TAG, font=fs)
    tw = bb[2] - bb[0]
    _shadow_text(d, (W - 44 - tw, H - 56), SERIES_TAG, fs, SERIES)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())