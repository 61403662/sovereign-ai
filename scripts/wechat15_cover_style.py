"""Shared AI-15-style cover helpers (1280×720 — match sovereign-ai-15-cover-v1 layout)."""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG_TOP = (5, 24, 56)
BG_BOT = (16, 42, 82)
CYAN = (74, 178, 255)
CYAN_DIM = (42, 110, 160)
WHITE = (248, 250, 255)
SUB = (235, 242, 252)
ACCENT_LINE = (48, 130, 190)

# Match AI-15 / AI-20 headline weight
FS_HEAD = 58
FS_SUB = 36
FS_LABEL = 28


def font(size: int, *, bold: bool = True) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def gradient_bg() -> Image.Image:
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    return im


def dot_matrix(d: ImageDraw.ImageDraw, ox: int, oy: int, cols: int, rows: int, step: int) -> None:
    for row in range(rows):
        for col in range(cols):
            x = ox + col * step
            y = oy + row * step
            t = (col + row) / max(cols + rows - 2, 1)
            c = int(35 + t * 45)
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(c, c + 40, c + 70))


def dashed_connector(d: ImageDraw.ImageDraw, x1: int, y1: int, x2: int, y2: int) -> None:
    dist = math.hypot(x2 - x1, y2 - y1)
    n = max(int(dist // 12), 1)
    for i in range(n + 1):
        t = i / n
        x = int(x1 + (x2 - x1) * t)
        y = int(y1 + (y2 - y1) * t)
        if i % 2 == 0:
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=CYAN_DIM)


def draw_database(d: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0) -> None:
    s = scale
    w, h = int(56 * s), int(40 * s)
    x0, y0 = cx - w // 2, cy - h // 2 + int(10 * s)
    d.ellipse((x0, y0 - int(12 * s), x0 + w, y0 + int(12 * s)), outline=CYAN, width=4)
    d.rectangle((x0, y0, x0 + w, y0 + h), outline=CYAN, width=4)
    d.ellipse((x0, y0 + h - int(12 * s), x0 + w, y0 + h + int(12 * s)), outline=CYAN, width=4)
    d.line((x0, y0, x0, y0 + h), fill=CYAN, width=4)
    d.line((x0 + w, y0, x0 + w, y0 + h), fill=CYAN, width=4)


def draw_chip(d: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0) -> None:
    s = scale
    half = int(40 * s)
    d.rounded_rectangle((cx - half, cy - half, cx + half, cy + half), radius=8, outline=CYAN, width=4)
    inner = int(26 * s)
    d.rectangle((cx - inner, cy - inner, cx + inner, cy + inner), outline=CYAN_DIM, width=2)
    for i in range(-2, 3):
        px = cx + i * int(13 * s)
        d.line((px, cy - half - int(10 * s), px, cy - half), fill=CYAN, width=3)
        d.line((px, cy + half, px, cy + half + int(10 * s)), fill=CYAN, width=3)
        py = cy + i * int(13 * s)
        d.line((cx - half - int(10 * s), py, cx - half, py), fill=CYAN, width=3)
        d.line((cx + half, py, cx + half + int(10 * s), py), fill=CYAN, width=3)


def draw_layers(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    for i, dy in enumerate((24, 0, -24)):
        col = CYAN if i == 1 else CYAN_DIM
        d.rounded_rectangle((cx - 44, cy - 18 + dy, cx + 44, cy + 22 + dy), radius=5, outline=col, width=3)
        d.line((cx - 26, cy + 2 + dy, cx + 22, cy + 2 + dy), fill=col, width=3)


def draw_eval_shield(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), outline=CYAN, width=4)
    d.line((cx - 18, cy + 2, cx - 6, cy + 18), fill=CYAN, width=5)
    d.line((cx - 6, cy + 18, cx + 22, cy - 16), fill=CYAN, width=5)


TITLE_MARGIN_X = 48


def title_block_ai15(
    d: ImageDraw.ImageDraw,
    headline: str,
    subtitle: str,
    *,
    align: str = "center",
    head_size: int = FS_HEAD,
    sub_size: int = FS_SUB,
) -> int:
    """Headline → underline → subtitle. align: center | left. Returns y below subtitle."""
    f_head = font(head_size)
    f_sub = font(sub_size)
    hy = 40
    hb = d.textbbox((0, 0), headline, font=f_head)
    hw = hb[2] - hb[0]
    if align == "left":
        hx = TITLE_MARGIN_X
    else:
        hx = (W - hw) // 2
    d.text((hx, hy), headline, font=f_head, fill=WHITE)

    line_y = hy + (hb[3] - hb[1]) + 12
    line_len = min(max(hw, 280), 520) if align == "left" else 300
    lx1 = hx if align == "left" else W // 2 - line_len // 2
    d.line((lx1, line_y, lx1 + line_len, line_y), fill=ACCENT_LINE, width=3)

    sy = line_y + 18
    sb = d.textbbox((0, 0), subtitle, font=f_sub)
    if align == "left":
        sx = TITLE_MARGIN_X
    else:
        sw = sb[2] - sb[0]
        sx = (W - sw) // 2
    d.text((sx, sy), subtitle, font=f_sub, fill=SUB)
    return sy + (sb[3] - sb[1]) + 8


def icon_pair_ai15(
    d: ImageDraw.ImageDraw,
    top_y: int,
    left_icon,
    left_label: str,
    right_icon,
    right_label: str,
) -> None:
    lx, rx = 290, W - 290
    ly = top_y + 24
    left_icon(d, lx, ly)
    right_icon(d, rx, ly)
    dashed_connector(d, lx + 85, ly, rx - 85, ly)

    fl = font(FS_LABEL)
    lb = d.textbbox((0, 0), left_label, font=fl)
    rb = d.textbbox((0, 0), right_label, font=fl)
    d.text((lx - (lb[2] - lb[0]) // 2, ly + 72), left_label, font=fl, fill=WHITE)
    d.text((rx - (rb[2] - rb[0]) // 2, ly + 72), right_label, font=fl, fill=WHITE)