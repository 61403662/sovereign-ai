"""Shared helpers for 024 WeChat body figures (mobile-readable type)."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# WeChat正文图宽上限 1080；字号按手机缩放后仍可读
W = 1080
PAD = 36
INNER_PAD = 28
PANEL = (22, 38, 62)
PANEL_EDGE = (90, 180, 230)
TEXT_TITLE = (255, 255, 255)
TEXT_SUB = (210, 228, 248)
TEXT_BODY = (252, 253, 255)
TEXT_MUTED = (225, 235, 248)
CYAN = (80, 220, 255)
ORANGE = (255, 175, 85)

# 逻辑字号（px）
FS_TITLE = 36
FS_SUB = 24
FS_HEAD = 26
FS_BODY = 22
FS_SMALL = 20


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def new_figure(height: int) -> tuple[Image.Image, ImageDraw.ImageDraw, int]:
    im = Image.new("RGB", (W, height), (240, 244, 250))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PAD, PAD, W - PAD, height - PAD), radius=24, fill=PANEL, outline=PANEL_EDGE, width=4)
    inner = PAD + INNER_PAD
    return im, d, inner


def content_width(inner: int) -> int:
    return W - 2 * inner


def draw_wrapped(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    max_w: int,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    line_gap: int = 8,
) -> int:
    """Return y after last line."""
    if not text:
        return y
    lines: list[str] = []
    line = ""
    for ch in text:
        test = line + ch
        if d.textbbox((0, 0), test, font=fnt)[2] - d.textbbox((0, 0), test, font=fnt)[0] > max_w:
            if line:
                lines.append(line)
            line = ch
        else:
            line = test
    if line:
        lines.append(line)
    bb0 = d.textbbox((0, 0), "国", font=fnt)
    lh = bb0[3] - bb0[1] + line_gap
    cy = y
    for ln in lines:
        d.text((x, cy), ln, font=fnt, fill=fill)
        cy += lh
    return cy