"""WeChat cover · 024 — datacenter scene + mapped text zones."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from wechat024_cover_layout import (
    BRAND,
    FS_BRAND,
    FS_ROW,
    FS_ROW_SUB,
    FS_SUB,
    FS_TAG,
    FS_TITLE,
    H,
    ROW,
    ROW_SUB,
    SUB,
    TAG,
    TITLE_ACCENT,
    TITLE_MAIN,
    W,
)
from wechat024_cover_scene import draw_datacenter_scene

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-cover-v1.jpg"

CYAN = (90, 225, 255)
ORANGE = (255, 175, 85)
WHITE = (255, 255, 255)
TEXT_BRIGHT = (230, 242, 255)


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _text_scrim(d: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x1, y1, x2, y2 = box
    d.rounded_rectangle((x1, y1, x2, y2), radius=12, fill=(5, 14, 28))


def main() -> int:
    im = Image.new("RGB", (W, H), (8, 16, 32))
    draw_datacenter_scene(im)
    d = ImageDraw.Draw(im)

    f_title = _font(FS_TITLE)
    f_sub = _font(FS_SUB)
    f_row = _font(FS_ROW)
    f_row_sub = _font(FS_ROW_SUB)
    f_tag = _font(FS_TAG)
    f_brand = _font(FS_BRAND)

    # 系列 · 左上
    _text_scrim(d, (32, 24, 320, 78))
    d.text((44, 36), BRAND, font=f_brand, fill=ORANGE)

    # 概念篇 · 右上
    tb = d.textbbox((0, 0), TAG, font=f_tag)
    tw = tb[2] - tb[0]
    px = W - 44 - tw - 20
    _text_scrim(d, (px - 8, 24, W - 32, 78))
    d.text((px, 36), TAG, font=f_tag, fill=WHITE)

    # 副标 · 左下
    _text_scrim(d, (32, H - 132, 580, H - 66))
    d.text((44, H - 118), SUB, font=f_sub, fill=CYAN)

    # 主标题 · 右下（参考图位置）
    line1 = TITLE_MAIN
    line2 = TITLE_ACCENT
    b1 = d.textbbox((0, 0), line1, font=f_title)
    b2 = d.textbbox((0, 0), line2, font=f_title)
    w1, w2 = b1[2] - b1[0], b2[2] - b2[0]
    max_w = max(w1, w2)
    tx = W - 48 - max_w
    ty = H - 128
    _text_scrim(d, (tx - 16, ty - 12, W - 28, H - 28))
    d.text((tx + max_w - w1, ty), line1, font=f_title, fill=WHITE)
    d.text((tx + max_w - w2, ty + 58), line2, font=f_title, fill=ORANGE)

    # 三列 · 底栏中段
    chip_y = H - 188
    _text_scrim(d, (100, chip_y - 10, W - 100, chip_y + 52))
    n = len(ROW)
    cw = (W - 200) // n
    for i, (title, sub) in enumerate(zip(ROW, ROW_SUB)):
        cx = 100 + i * cw + cw // 2
        tt = d.textbbox((0, 0), title, font=f_row)
        st = d.textbbox((0, 0), sub, font=f_row_sub)
        d.text((cx - (tt[2] - tt[0]) // 2, chip_y), title, font=f_row, fill=WHITE)
        d.text((cx - (st[2] - st[0]) // 2, chip_y + 32), sub, font=f_row_sub, fill=TEXT_BRIGHT)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())