"""WeChat cover · 024 fine-tuning vs RAG boundary topic."""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-cover-v1.jpg"
W, H = 1200, 512

TITLE_L1 = "什么时候微调，"
TITLE_L2 = "什么时候只改索引？"
SUB = "价钱仍信 SQL · eval 仍守门"
BRAND = "主权 AI 专题 · P1"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _bg() -> Image.Image:
    im = Image.new("RGB", (W, H), (38, 58, 92))
    px = im.load()
    for y in range(H):
        for x in range(W):
            t = y / (H - 1)
            r = int(48 + 30 * t)
            g = int(72 + 25 * t)
            b = int(110 + 35 * t)
            px[x, y] = (r, g, b)
    return im


def _glow(base: Image.Image, cx: int, cy: int, r: int, rgb: tuple[int, int, int]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(r, 0, -5):
        d.ellipse((cx - i, cy - i, cx + i, cy + i), fill=(*rgb, int(30 * (i / r) ** 2)))
    layer = layer.filter(ImageFilter.GaussianBlur(6))
    base.paste(layer, mask=layer.split()[3])


def _draw_weights(d: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=16, outline=(255, 160, 90), width=3, fill=(45, 35, 55))
    d.text((x0 + 16, y0 + 12), "微调 LoRA", font=_font(18, True), fill=(255, 200, 150))
    for row in range(5):
        for col in range(8):
            bx = x0 + 20 + col * 34
            by = y0 + 48 + row * 28
            c = 80 + (row + col) * 8
            d.rectangle((bx, by, bx + 26, by + 18), fill=(c, 90, 140))
    d.text((x0 + 16, y0 + h - 36), "改权重 · 口吻/格式", font=_font(14), fill=(220, 210, 230))


def _draw_rag(d: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=16, outline=(90, 240, 255), width=3, fill=(20, 50, 72))
    d.text((x0 + 16, y0 + 12), "RAG / ingest", font=_font(18, True), fill=(160, 235, 255))
    for i in range(4):
        fy = y0 + 50 + i * 42
        d.rectangle((x0 + 20, fy, x0 + w - 20, fy + 30), outline=(100, 200, 230), width=1, fill=(30, 70, 95))
        d.line((x0 + 28, fy + 10, x0 + w - 40, fy + 10), fill=(120, 220, 245), width=2)
        d.line((x0 + 28, fy + 20, x0 + w - 80, fy + 20), fill=(90, 180, 210), width=2)
    d.text((x0 + 16, y0 + h - 36), "改索引 · 规矩与引用", font=_font(14), fill=(200, 230, 245))


def _draw_sql_badge(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    d.ellipse((cx - 52, cy - 28, cx + 52, cy + 28), fill=(40, 120, 80), outline=(160, 255, 200), width=2)
    d.text((cx - 40, cy - 14), "SQL=价钱", font=_font(16, True), fill=(230, 255, 240))


def main() -> int:
    base = _bg().convert("RGBA")
    _glow(base, 900, 280, 160, (60, 180, 255))
    _glow(base, 350, 300, 140, (255, 120, 80))
    d = ImageDraw.Draw(base)

    f1, f2, fs, fm = _font(30, True), _font(40, True), _font(17, True), _font(17, True)
    tx, ty = 40, 28
    d.text((tx + 1, ty + 1), TITLE_L1, font=f1, fill=(25, 40, 65))
    d.text((tx, ty), TITLE_L1, font=f1, fill=(255, 255, 255))
    ty += 38
    d.text((tx + 1, ty + 1), TITLE_L2, font=f2, fill=(160, 80, 30))
    d.text((tx, ty), TITLE_L2, font=f2, fill=(255, 175, 85))
    ty += 50
    d.text((tx, ty), SUB, font=fs, fill=(210, 235, 255))

    _draw_weights(d, 560, 130, 280, 220)
    _draw_rag(d, 870, 130, 280, 220)
    _draw_sql_badge(d, 715, 400)

    mx, my = 715, 240
    for a in range(0, 360, 12):
        rad = math.radians(a)
        d.line(
            (mx, my, mx + int(math.cos(rad) * 36), my + int(math.sin(rad) * 36)),
            fill=(255, 255, 255, 60),
            width=1,
        )
    d.text((mx - 14, my - 14), "+", font=_font(28, True), fill=(255, 255, 255))

    bb = d.textbbox((0, 0), BRAND, font=fm)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    d.text((W - 44 - bw, H - 44 - bh), BRAND, font=fm, fill=(255, 245, 220))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(OUT, "JPEG", quality=94, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())