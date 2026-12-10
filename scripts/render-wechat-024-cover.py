"""WeChat cover · 024 — AI series look: one hero card + circuit bg."""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-cover-v1.jpg"

W, H = 1200, 512
BG_TOP = (10, 22, 48)
BG_BOT = (18, 42, 78)
CYAN = (56, 210, 235)
CYAN_DIM = (35, 140, 175)
ORANGE = (255, 158, 62)
WHITE = (248, 252, 255)
MUTED = (175, 190, 210)
CARD_FILL = (14, 32, 58)
CARD_BORDER = (48, 185, 215)

TITLE_MAIN = "主权 "
TITLE_ACCENT = "关于调整"
SUB = "跑通之后还要会「调」—— 先索引与配置，最后才动权重"
ROW = ("规矩 · 索引", "数字 · SQL 库", "口吻 · 配置到 LoRA")
ROW_SUB = ("ingest · 引用", "价钱勿训进模型", "轻 → 重")
TAG = "概念篇 · 下篇四个实操例子"
FOOT = "数字信库 · 规矩信索引 · eval 守门"
BRAND = "主权 AI 专题"

CARD_MARGIN_X = 52
CARD_Y1, CARD_Y2 = 58, 438


def _fonts() -> tuple:
    windir = os.environ.get("WINDIR", r"C:\Windows")
    paths = []
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        paths.extend([base / "msyhbd.ttc", base / "msyh.ttc"])
    bold = next(p for p in paths if p.name == "msyhbd.ttc" and p.is_file())
    regular = next(p for p in paths if p.name == "msyh.ttc" and p.is_file())
    return (
        ImageFont.truetype(str(bold), 50, index=0),
        ImageFont.truetype(str(bold), 24, index=0),
        ImageFont.truetype(str(bold), 18, index=0),
        ImageFont.truetype(str(regular), 15, index=0),
        ImageFont.truetype(str(bold), 16, index=0),
    )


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
        for i in range(12):
            x0 = cx + flip_x * (16 + i * 16)
            y0 = cy + flip_y * (12 + (i % 4) * 10)
            x1 = x0 + flip_x * (36 + (i % 3) * 22)
            y1 = y0 + flip_y * (22 - (i % 3) * 7)
            d.line((x0, y0, x1, y1), fill=CYAN, width=2 if i % 3 == 0 else 1)
            if i % 2 == 0:
                d.ellipse((x1 - 4, y1 - 4, x1 + 4, y1 + 4), fill=CYAN_DIM)

    corner(0, 0, 1, 1)
    corner(W, 0, -1, 1)
    corner(0, H, 1, -1)
    corner(W, H, -1, -1)


def _gear_icon(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=CYAN, width=2)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        d.line(
            (cx + int((r + 4) * math.cos(rad)), cy + int((r + 4) * math.sin(rad)),
             cx + int((r + 12) * math.cos(rad)), cy + int((r + 12) * math.sin(rad))),
            fill=CYAN, width=2,
        )


def main() -> int:
    f_title, f_sub, f_row, f_small, f_tag = _fonts()
    im = _gradient_bg()
    d = ImageDraw.Draw(im)
    _circuit_overlay(d)

    x1, y1 = CARD_MARGIN_X, CARD_Y1
    x2, y2 = W - CARD_MARGIN_X, CARD_Y2
    d.rounded_rectangle((x1 - 3, y1 - 3, x2 + 3, y2 + 3), radius=22, outline=(28, 95, 125), width=3)
    d.rounded_rectangle((x1, y1, x2, y2), radius=20, fill=CARD_FILL, outline=CARD_BORDER, width=3)

    # title inside card, centered
    tw0 = d.textbbox((0, 0), TITLE_MAIN, font=f_title)[2]
    tw1 = d.textbbox((0, 0), TITLE_ACCENT, font=f_title)[2]
    ttx = (W - tw0 - tw1) // 2
    tty = y1 + 28
    d.text((ttx, tty), TITLE_MAIN, font=f_title, fill=WHITE)
    d.text((ttx + tw0, tty), TITLE_ACCENT, font=f_title, fill=ORANGE)

    sw = d.textbbox((0, 0), SUB, font=f_sub)[2]
    d.text(((W - sw) // 2, tty + 58), SUB, font=f_sub, fill=CYAN)

    div_y = tty + 100
    d.line((x1 + 40, div_y, x2 - 40, div_y), fill=CYAN_DIM, width=2)
    d.ellipse((W // 2 - 5, div_y - 5, W // 2 + 5, div_y + 5), fill=ORANGE)

    # one card — three topics as columns (not separate boxes)
    col_w = (x2 - x1 - 80) // 3
    base_y = div_y + 28
    icons_x = [x1 + 40 + col_w // 2, x1 + 40 + col_w + col_w // 2, x1 + 40 + 2 * col_w + col_w // 2]
    for i, (title, sub) in enumerate(zip(ROW, ROW_SUB)):
        cx = icons_x[i]
        if i == 0:
            for j, w in enumerate((36, 28, 20)):
                d.rounded_rectangle((cx - w // 2, base_y + j * 12, cx + w // 2, base_y + j * 12 + 8), radius=2, outline=CYAN, width=1, fill=(22, 50, 78))
        elif i == 1:
            d.rounded_rectangle((cx - 28, base_y, cx + 28, base_y + 34), radius=4, outline=CYAN, width=2, fill=(22, 50, 78))
            d.text((cx - 18, base_y + 6), "SQL", font=f_tag, fill=ORANGE)
        else:
            _gear_icon(d, cx, base_y + 18, 16)

        col_x = x1 + 40 + i * col_w
        tw = d.textbbox((0, 0), title, font=f_row)[2]
        d.text((col_x + (col_w - tw) // 2, base_y + 52), title, font=f_row, fill=WHITE)
        stw = d.textbbox((0, 0), sub, font=f_small)[2]
        d.text((col_x + (col_w - stw) // 2, base_y + 78), sub, font=f_small, fill=MUTED)
        if i < 2:
            vx = x1 + 40 + (i + 1) * col_w
            d.line((vx, base_y + 8, vx, base_y + 95), fill=(40, 100, 130), width=1)

    # bottom of hero card
    pill_y = y2 - 88
    d.rounded_rectangle((W // 2 - 260, pill_y, W // 2 + 260, pill_y + 36), radius=18, fill=(18, 48, 72), outline=CYAN_DIM, width=2)
    ptw = d.textbbox((0, 0), TAG, font=f_tag)[2]
    d.text((W // 2 - ptw // 2, pill_y + 9), TAG, font=f_tag, fill=WHITE)

    ftw = d.textbbox((0, 0), FOOT, font=f_small)[2]
    d.text((W // 2 - ftw // 2, pill_y + 44), FOOT, font=f_small, fill=MUTED)

    bb = d.textbbox((0, 0), BRAND, font=f_tag)
    bw = bb[2] - bb[0]
    d.text((W - 44 - bw, H - 34), BRAND, font=f_tag, fill=ORANGE)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())