"""WeChat cover · ESR two futures (023) — bright, dual cards, text corners."""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-023-cover-v1.jpg"
W, H = 1200, 512

TITLE_L1 = "你更愿意生活在"
TITLE_L2 = "哪种未来？"
SUB = "ESR · 黄仁勋与开放 AI 产业链全文译"
BRAND = "主权 AI 专题"

PAD_L, PAD_BR = 40, 48


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _bright_bg() -> Image.Image:
    top = (42, 62, 98)
    bot = (28, 48, 82)
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = y / (H - 1)
        for x in range(W):
            u = x / (W - 1)
            r = int(top[0] + (bot[0] - top[0]) * t + u * 12)
            g = int(top[1] + (bot[1] - top[1]) * t + u * 8)
            b = int(top[2] + (bot[2] - top[2]) * t + (1 - u) * 6)
            px[x, y] = (min(255, r), min(255, g), min(255, b))
    return im


def _top_left_scrim(base: Image.Image) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for y in range(160):
        a = int(90 * (1 - y / 160))
        d.line([(0, y), (min(620, W), y)], fill=(255, 255, 255, a))
    base.paste(layer, mask=layer.split()[3])


def _soft_glow(base: Image.Image, cx: int, cy: int, r: int, rgb: tuple[int, int, int]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(r, 0, -6):
        a = int(35 * (i / r) ** 1.5)
        d.ellipse((cx - i, cy - i, cx + i, cy + i), fill=(*rgb, a))
    layer = layer.filter(ImageFilter.GaussianBlur(8))
    base.paste(layer, mask=layer.split()[3])


def _caption_below(
    d: ImageDraw.ImageDraw, x0: int, w: int, y: int, line1: str, line2: str
) -> None:
    fc, fs = _font(17, True), _font(14)
    d.text((x0 + 13, y + 1), line1, font=fc, fill=(22, 38, 58))
    d.text((x0 + 12, y), line1, font=fc, fill=(255, 255, 255))
    d.text((x0 + 13, y + 23), line2, font=fs, fill=(22, 38, 58))
    d.text((x0 + 12, y + 22), line2, font=fs, fill=(210, 228, 245))


def _draw_closed_future(d: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    """Monopoly cloud API — richer: datacenter + lock + eye + subscription."""
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=20, fill=(55, 38, 72), outline=(255, 120, 140), width=3)
    cx = x0 + w // 2
    # datacenter stacks
    for i, (bw, bh) in enumerate([(36, 72), (48, 88), (32, 60)]):
        bx = cx - 70 + i * 48
        by = y0 + 52
        d.rounded_rectangle((bx, by + (88 - bh), bx + bw, by + 88), radius=4, fill=(75, 50, 95), outline=(200, 100, 120), width=1)
        for row in range(3):
            d.line((bx + 6, by + 88 - bh + 14 + row * 18, bx + bw - 6, by + 88 - bh + 14 + row * 18), fill=(255, 90, 110), width=2)
    # cloud on top
    cy = y0 + 42
    for ox in (-44, -8, 28):
        d.ellipse((cx + ox - 32, cy - 20, cx + ox + 32, cy + 24), fill=(120, 80, 130))
    d.rectangle((cx - 52, cy + 10, cx + 52, cy + 30), fill=(120, 80, 130))
    # lock center
    lx, ly = cx - 22, y0 + h // 2 + 10
    d.rounded_rectangle((lx, ly, lx + 44, ly + 40), radius=6, fill=(180, 70, 90), outline=(255, 200, 210), width=2)
    d.arc((lx + 6, ly - 28, lx + 38, ly + 6), 180, 0, fill=(255, 220, 230), width=4)
    # surveillance eye
    ex = cx + 58
    ey = y0 + h // 2 - 20
    d.ellipse((ex - 22, ey - 14, ex + 22, ey + 14), outline=(255, 160, 170), width=2)
    d.ellipse((ex - 8, ey - 8, ex + 8, ey + 8), fill=(255, 100, 120))
    # $ subscription
    d.text((x0 + 24, y0 + h - 52), "$$", font=_font(28, True), fill=(255, 200, 120))
    d.text((x0 + 72, y0 + h - 46), "/月", font=_font(16), fill=(255, 230, 200))


def _draw_open_future(d: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
    """Local open AI — home tower, laptop, nodes, open padlock."""
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=20, fill=(22, 58, 88), outline=(90, 230, 255), width=3)
    cx = x0 + w // 2
    # home mini server
    sx, sy = x0 + 48, y0 + 70
    d.rounded_rectangle((sx, sy, sx + 56, sy + 100), radius=6, fill=(30, 90, 120), outline=(120, 220, 255), width=2)
    for i in range(4):
        d.ellipse((sx + 14, sy + 18 + i * 20, sx + 42, sy + 32 + i * 20), fill=(60, 200, 240))
    # laptop
    lx, ly = cx - 20, y0 + 95
    d.rounded_rectangle((lx - 50, ly, lx + 50, ly + 62), radius=4, fill=(35, 100, 130), outline=(140, 235, 255), width=2)
    d.rectangle((lx - 58, ly + 62, lx + 58, ly + 72), fill=(50, 120, 150))
    d.line((lx - 35, ly + 18, lx + 35, ly + 18), fill=(100, 240, 255), width=2)
    d.line((lx - 35, ly + 32, lx + 20, ly + 32), fill=(80, 200, 230), width=2)
    # phone
    px, py = x0 + w - 98, y0 + 108
    d.rounded_rectangle((px, py, px + 36, py + 68), radius=5, fill=(40, 110, 140), outline=(120, 230, 255), width=2)
    d.ellipse((px + 12, py + 52, px + 24, py + 60), outline=(100, 220, 255), width=1)
    # mesh nodes + lines
    nodes = [(cx + 70, y0 + 88), (cx + 95, y0 + 160), (cx + 40, y0 + 185), (cx - 30, y0 + 150)]
    hub = (cx + 10, y0 + 130)
    for nx, ny in nodes:
        d.line((hub[0], hub[1], nx, ny), fill=(80, 210, 255), width=2)
        d.ellipse((nx - 12, ny - 12, nx + 12, ny + 12), fill=(255, 180, 70), outline=(255, 240, 200), width=2)
    d.ellipse((hub[0] - 14, hub[1] - 14, hub[0] + 14, hub[1] + 14), fill=(70, 220, 255))
    # open padlock
    ox, oy = cx - 18, y0 + h - 78
    d.rounded_rectangle((ox, oy + 16, ox + 36, oy + 52), radius=4, fill=(60, 180, 120), outline=(160, 255, 200), width=2)
    d.arc((ox + 4, oy - 8, ox + 32, oy + 22), 0, 180, fill=(160, 255, 200), width=4)
    d.text((ox + 8, oy + 24), "OPEN", font=_font(11, True), fill=(220, 255, 235))


def main() -> int:
    base = _bright_bg().convert("RGBA")
    _top_left_scrim(base)
    _soft_glow(base, 300, 120, 180, (200, 220, 255))
    _soft_glow(base, 900, 340, 220, (80, 200, 255))

    d = ImageDraw.Draw(base)

    # top-left titles (no box) — keep above card band
    f1, f2, fs = _font(32, True), _font(44, True), _font(17, True)
    fm = _font(18, True)
    tx, ty = PAD_L, 26
    d.text((tx + 2, ty + 2), TITLE_L1, font=f1, fill=(20, 35, 60))
    d.text((tx, ty), TITLE_L1, font=f1, fill=(255, 255, 255))
    ty += 40
    d.text((tx + 2, ty + 2), TITLE_L2, font=f2, fill=(180, 90, 30))
    d.text((tx, ty), TITLE_L2, font=f2, fill=(255, 145, 55))
    # cards below main title (subtitle sits above right card only)
    card_y, card_h = 150, 248
    lw, gap = 520, 40
    lx1 = (W - lw * 2 - gap) // 2
    lx2 = lx1 + lw + gap

    # Subtitle: plain text, vertically centered in gap above right (2nd) card
    band_top, band_bot = 24, card_y - 14
    sub_bb = d.textbbox((0, 0), SUB, font=fs)
    sw, sh = sub_bb[2] - sub_bb[0], sub_bb[3] - sub_bb[1]
    sub_x = lx2 + (lw - sw) // 2
    sub_y = (band_top + band_bot - sh) // 2 - sub_bb[1]
    d.text((sub_x + 1, sub_y + 1), SUB, font=fs, fill=(22, 38, 58))
    d.text((sub_x, sub_y), SUB, font=fs, fill=(220, 240, 255))

    _draw_closed_future(d, lx1, card_y, lw, card_h)
    _draw_open_future(d, lx2, card_y, lw, card_h)
    cap_y = card_y + card_h + 12
    _caption_below(d, lx1, lw, cap_y, "垄断订阅 · 云端锁定", "昂贵 · 口径不可核对")
    _caption_below(d, lx2, lw, cap_y, "开放权重 · 本机部署", "廉价 · 私有「机器人」")

    # vs pill between cards
    mx = lx1 + lw + gap // 2
    my = card_y + card_h // 2
    d.ellipse((mx - 22, my - 22, mx + 22, my + 22), fill=(50, 75, 110), outline=(255, 255, 255), width=2)
    d.text((mx - 10, my - 16), "VS", font=_font(18, True), fill=(255, 255, 255))

    # bottom-right brand
    bb = d.textbbox((0, 0), BRAND, font=fm)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx, by = W - PAD_BR - bw, H - PAD_BR - bh
    d.text((bx + 1, by + 1), BRAND, font=fm, fill=(30, 50, 80))
    d.text((bx, by), BRAND, font=fm, fill=(255, 248, 230))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(OUT, "JPEG", quality=94, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())