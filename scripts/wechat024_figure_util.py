"""Shared helpers for 024 WeChat body figures."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1080
PAD = 28
PANEL = (28, 42, 68)
PANEL_EDGE = (100, 140, 190)
TITLE_CLR = (255, 255, 255)
SUB_CLR = (180, 210, 245)
CYAN = (56, 210, 235)
ORANGE = (255, 158, 62)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def new_figure(height: int) -> tuple[Image.Image, ImageDraw.ImageDraw, int]:
    im = Image.new("RGB", (W, height), (248, 250, 252))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PAD, PAD, W - PAD, height - PAD), radius=20, fill=PANEL, outline=PANEL_EDGE, width=3)
    inner = PAD + 20
    return im, d, inner