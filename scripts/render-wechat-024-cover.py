"""WeChat cover · 024 — hero card; large type for 900×383 WeChat thumb."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-cover-v1.jpg"

W, H = 1200, 512
BG_TOP = (10, 22, 48)
BG_BOT = (18, 42, 78)
CYAN = (70, 220, 255)
CYAN_DIM = (40, 150, 185)
ORANGE = (255, 168, 72)
WHITE = (255, 255, 255)
TEXT_BRIGHT = (235, 245, 255)
CARD_FILL = (14, 32, 58)
CARD_BORDER = (48, 185, 215)

TITLE_MAIN = "主权 "
TITLE_ACCENT = "关于调整"
SUB = "先索引与配置 · 最后才动权重"
ROW = ("规矩 · 索引", "数字 · SQL", "口吻 · LoRA")
ROW_SUB = ("ingest", "只信库", "轻→重")
TAG = "概念篇"
BRAND = "主权 AI 专题"

CARD_MARGIN_X = 44
CARD_Y1, CARD_Y2 = 48, 448

# 源图 1200 宽；公众号缩到 900×383 后仍可读 → 副文偏大
FS_TITLE = 56
FS_SUB = 32
FS_ROW = 28
FS_ROW_SUB = 24
FS_TAG = 28
FS_BRAND = 24


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _gradient_bg() -> Image.Image:
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t)
        for x in range(W):
            u = x / (W - 1)
            px[x, y] = (
                min(255, r + int(10 * u)),
                min(255, g + int(8 * u)),
                min(255, b + int(12 * (1 - u * 0.25))),
            )
    return im


def _circuit_overlay(d: ImageDraw.ImageDraw) -> None:
    def corner(cx: int, cy: int, flip_x: int, flip_y: int) -> None:
        for i in range(10):
            x0 = cx + flip_x * (16 + i * 16)
            y0 = cy + flip_y * (12 + (i % 4) * 10)
            x1 = x0 + flip_x * (34 + (i % 3) * 20)
            y1 = y0 + flip_y * (20 - (i % 3) * 7)
            d.line((x0, y0, x1, y1), fill=CYAN, width=2 if i % 3 == 0 else 1)

    corner(0, 0, 1, 1)
    corner(W, 0, -1, 1)
    corner(0, H, 1, -1)
    corner(W, H, -1, -1)


def main() -> int:
    f_title = _font(FS_TITLE)
    f_sub = _font(FS_SUB)
    f_row = _font(FS_ROW)
    f_row_sub = _font(FS_ROW_SUB)
    f_tag = _font(FS_TAG)
    f_brand = _font(FS_BRAND)

    im = _gradient_bg()
    d = ImageDraw.Draw(im)
    _circuit_overlay(d)

    x1, y1 = CARD_MARGIN_X, CARD_Y1
    x2, y2 = W - CARD_MARGIN_X, CARD_Y2
    d.rounded_rectangle((x1 - 3, y1 - 3, x2 + 3, y2 + 3), radius=22, outline=(28, 95, 125), width=3)
    d.rounded_rectangle((x1, y1, x2, y2), radius=20, fill=CARD_FILL, outline=CARD_BORDER, width=3)

    tw0 = d.textbbox((0, 0), TITLE_MAIN, font=f_title)[2]
    tw1 = d.textbbox((0, 0), TITLE_ACCENT, font=f_title)[2]
    ttx = (W - tw0 - tw1) // 2
    tty = y1 + 22
    d.text((ttx, tty), TITLE_MAIN, font=f_title, fill=WHITE)
    d.text((ttx + tw0, tty), TITLE_ACCENT, font=f_title, fill=ORANGE)

    sw = d.textbbox((0, 0), SUB, font=f_sub)[2]
    d.text(((W - sw) // 2, tty + 64), SUB, font=f_sub, fill=CYAN)

    div_y = tty + 118
    d.line((x1 + 36, div_y, x2 - 36, div_y), fill=CYAN_DIM, width=3)
    d.ellipse((W // 2 - 6, div_y - 6, W // 2 + 6, div_y + 6), fill=ORANGE)

    col_w = (x2 - x1 - 72) // 3
    base_y = div_y + 32
    for i, (title, sub) in enumerate(zip(ROW, ROW_SUB)):
        col_x = x1 + 36 + i * col_w
        tw = d.textbbox((0, 0), title, font=f_row)[2]
        d.text((col_x + (col_w - tw) // 2, base_y), title, font=f_row, fill=WHITE)
        stw = d.textbbox((0, 0), sub, font=f_row_sub)[2]
        d.text((col_x + (col_w - stw) // 2, base_y + 40), sub, font=f_row_sub, fill=TEXT_BRIGHT)
        if i < 2:
            vx = x1 + 36 + (i + 1) * col_w
            d.line((vx, base_y - 4, vx, base_y + 72), fill=(50, 110, 145), width=2)

    pill_y = y2 - 58
    ptw = d.textbbox((0, 0), TAG, font=f_tag)[2]
    pw = ptw + 48
    px = (W - pw) // 2
    d.rounded_rectangle((px, pill_y, px + pw, pill_y + 44), radius=22, fill=(18, 48, 72), outline=CYAN_DIM, width=2)
    d.text((px + (pw - ptw) // 2, pill_y + 8), TAG, font=f_tag, fill=WHITE)

    bb = d.textbbox((0, 0), BRAND, font=f_brand)
    bw = bb[2] - bb[0]
    d.text((W - 40 - bw, H - 38), BRAND, font=f_brand, fill=ORANGE)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())