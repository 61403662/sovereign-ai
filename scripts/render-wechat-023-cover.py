"""WeChat cover · ESR「Huang / commoditize cofactors」long post (023 full translation).

Output: assets/sovereign-ai-023-cover-v1.jpg (1200x512) → prepare-wechat-images.py 023
"""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-023-cover-v1.jpg"
W, H = 1200, 512

TITLE = "黄仁勋与开放 AI"
SUB = "ESR 谈「汽车与汽油」式的产业链"
BRAND = "主权 AI 专题 · 全文译"
PAD = 44

BG0 = (6, 14, 32)
BG1 = (12, 28, 54)
CYAN = (56, 220, 245)
CYAN_DIM = (28, 110, 140)
WHITE = (255, 255, 255)
MUTED = (175, 195, 215)
ACCENT = (255, 180, 60)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _gradient() -> Image.Image:
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = y / (H - 1)
        for x in range(W):
            u = x / (W - 1)
            r = int(BG0[0] + (BG1[0] - BG0[0]) * t + u * 8)
            g = int(BG0[1] + (BG1[1] - BG0[1]) * t)
            b = int(BG0[2] + (BG1[2] - BG0[2]) * t + (1 - u) * 10)
            px[x, y] = (r, g, b)
    return im


def _circuit(draw: ImageDraw.ImageDraw) -> None:
    for i in range(22):
        x0 = W - 320 + i * 14
        y0 = 40 + (i % 5) * 18
        x1 = x0 + 50 + (i % 3) * 20
        y1 = y0 + 30 - (i % 4) * 8
        draw.line((x0, y0, x1, y1), fill=CYAN_DIM, width=1)
    for i in range(16):
        bx = W - 280 + i * 22
        by = H - 120 + (i % 3) * 16
        draw.rectangle((bx, by, bx + 8, by + 8), outline=CYAN_DIM, width=1)


def _draw_open_mesh(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    """GPU hub + decentralized nodes (theme: open / local AI)."""
    r_core = 44
    draw.ellipse((cx - r_core, cy - r_core, cx + r_core, cy + r_core), outline=CYAN, width=3)
    draw.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(20, 45, 70))
    draw.rectangle((cx - 28, cy - 6, cx + 28, cy + 6), fill=CYAN_DIM)
    draw.rectangle((cx - 6, cy - 28, cx + 6, cy + 28), fill=CYAN_DIM)
    for a in range(0, 360, 60):
        rad = math.radians(a)
        nx = cx + int(math.cos(rad) * 118)
        ny = cy + int(math.sin(rad) * 118)
        draw.line((cx, cy, nx, ny), fill=CYAN_DIM, width=2)
        draw.ellipse((nx - 14, ny - 14, nx + 14, ny + 14), outline=ACCENT, width=2)
        draw.ellipse((nx - 5, ny - 5, nx + 5, ny + 5), fill=ACCENT)


def _title_plate(base: Image.Image, box: tuple[int, int, int, int]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(box, radius=12, fill=(10, 16, 28, 210), outline=(255, 255, 255, 70), width=1)
    base.paste(layer, mask=layer.split()[3])


def main() -> int:
    im = _gradient().convert("RGBA")
    d = ImageDraw.Draw(im)
    _circuit(d)
    _draw_open_mesh(d, W - 200, H // 2 + 10)

    ft, fs, fm = _font(46, True), _font(28, True), _font(19, True)
    probe = ImageDraw.Draw(im)
    tb = probe.textbbox((PAD, 0), TITLE, font=ft)
    sb = probe.textbbox((PAD, 0), SUB, font=fs)
    th = tb[3] - tb[1]
    sh = sb[3] - sb[1]
    y0, y1 = 32, 36 + th + 12 + sh + 18
    _title_plate(im, (PAD - 20, y0, PAD + max(tb[2], sb[2]) + 36, y1))

    d = ImageDraw.Draw(im)
    y = 38
    d.text((PAD, y), TITLE, font=ft, fill=WHITE)
    d.text((PAD, y + th + 10), SUB, font=fs, fill=MUTED)

    bb = d.textbbox((0, 0), BRAND, font=fm)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx, by = W - PAD - bw, H - PAD - bh
    d.text((bx, by), BRAND, font=fm, fill=(255, 235, 190))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())