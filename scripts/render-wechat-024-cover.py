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

WHITE = (255, 255, 255)
ORANGE = (255, 190, 90)
CYAN = (120, 235, 255)


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _shadow_text(d: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill, offset: int = 2) -> None:
    x, y = xy
    d.text((x + offset, y + offset), text, font=font, fill=(0, 30, 50))
    d.text((x, y), text, font=font, fill=fill)


def main() -> int:
    im = Image.new("RGB", (W, H), (12, 28, 55))
    draw_datacenter_scene(im)
    d = ImageDraw.Draw(im)

    f1 = _font(FS_TITLE1)
    f2 = _font(FS_TITLE2)
    fs = _font(FS_SERIES)

    # 左上：题目（双层便于手机读）
    tx, ty = 44, 36
    _shadow_text(d, (tx, ty), TITLE_LINE1, f1, WHITE)
    _shadow_text(d, (tx, ty + 62), TITLE_LINE2, f2, ORANGE)

    # 右下：专题篇标注
    bb = d.textbbox((0, 0), SERIES_TAG, font=fs)
    tw = bb[2] - bb[0]
    _shadow_text(d, (W - 44 - tw, H - 56), SERIES_TAG, fs, CYAN)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())