"""Bright datacenter / hologram background for 024 cover."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter


def draw_datacenter_scene(im: Image.Image) -> None:
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            t = y / (h - 1)
            u = x / (w - 1)
            # 更亮、偏青蓝霓虹
            r = int(12 + 25 * u + 8 * (1 - t))
            g = int(28 + 55 * t + 30 * u)
            b = int(55 + 90 * (1 - t) + 35 * (1 - u))
            px[x, y] = (min(255, r), min(255, g), min(255, b))

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    cx, cy = w // 2, int(h * 0.40)
    for r in range(200, 40, -20):
        a = int(8 + (200 - r) * 0.35)
        d.ellipse((cx - r, cy - r // 2, cx + r, cy + r // 2), fill=(60, 180, 255, a))

    random.seed(42)
    for _ in range(120):
        ang = random.uniform(0, math.pi * 2)
        dist = random.uniform(40, 320)
        x = int(cx + math.cos(ang) * dist)
        y = int(cy + math.sin(ang) * dist * 0.45)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(120, 230, 255, random.randint(60, 160)))

    _draw_aisle_racks(d, w, h)
    _draw_floor_grid(d, w, h)
    _draw_hologram(d, cx, cy)
    _draw_beams(d, w, h, cx, cy)

    overlay = overlay.filter(ImageFilter.GaussianBlur(0.4))
    im.paste(overlay, mask=overlay.split()[3])

    bloom = overlay.copy()
    bloom = bloom.filter(ImageFilter.GaussianBlur(14))
    im.paste(bloom, mask=bloom.split()[3])

    # 轻暗角（别压暗整体）
    vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    vd.rectangle((0, 0, w, h), fill=(0, 20, 40, 35))
    for i in range(25):
        a = int(i * 1.8)
        vd.rectangle((i, i, w - i, h - i), outline=(0, 0, 0, a), width=2)
    im.paste(vignette, mask=vignette.split()[3])


def _draw_aisle_racks(d: ImageDraw.ImageDraw, w: int, h: int) -> None:
    for side in (-1, 1):
        for i in range(7):
            px = w // 2 + side * (165 + i * 56)
            top = int(h * 0.10) + i * 4
            bot = h - int(h * 0.06)
            rw = 50 + (i % 3) * 5
            d.rounded_rectangle((px, top, px + rw, bot), radius=4, fill=(18, 40, 70, 220), outline=(80, 200, 255, 200), width=2)
            for row in range(9):
                ly = top + 20 + row * ((bot - top - 36) // 9)
                hot = row % 4 == 0
                col = (255, 200, 100) if hot else (80, 220, 255)
                a = 220 if hot else 160
                d.line((px + 5, ly, px + rw - 5, ly), fill=(*col, a), width=3 if hot else 2)


def _draw_floor_grid(d: ImageDraw.ImageDraw, w: int, h: int) -> None:
    vp_x, vp_y = w // 2, int(h * 0.32)
    for i in range(1, 16):
        t = i / 15
        y = int(vp_y + (h - vp_y) * t * 1.08)
        spread = int(70 + 450 * t * t)
        d.line((vp_x - spread, y, vp_x + spread, y), fill=(70, 200, 255, int(55 + 40 * t)), width=2)
    for i in range(-7, 8):
        x = vp_x + i * 65
        d.line((vp_x, vp_y, x, h + 30), fill=(60, 180, 255, 50), width=1)


def _draw_hologram(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    for r in range(130, 15, -12):
        a = int(20 + (130 - r) * 0.55)
        d.ellipse((cx - r, cy - r // 2, cx + r, cy + r // 2), outline=(100, 230, 255, a), width=3)
    body = [
        (cx, cy - 58),
        (cx - 30, cy - 8),
        (cx - 36, cy + 48),
        (cx - 14, cy + 48),
        (cx - 14, cy + 2),
        (cx + 14, cy + 2),
        (cx + 14, cy + 48),
        (cx + 36, cy + 48),
        (cx + 30, cy - 8),
    ]
    d.polygon(body, fill=(80, 210, 255, 130), outline=(160, 245, 255, 255))
    d.ellipse((cx - 20, cy - 76, cx + 20, cy - 40), fill=(120, 230, 255, 160), outline=(220, 250, 255, 255))
    d.line((cx - 90, cy + 15, cx - 38, cy), fill=(100, 240, 255, 220), width=3)
    d.line((cx + 90, cy + 15, cx + 38, cy), fill=(100, 240, 255, 220), width=3)


def _draw_beams(d: ImageDraw.ImageDraw, w: int, h: int, cx: int, cy: int) -> None:
    for x in (cx - 180, cx + 120, cx + 220):
        d.line((x, 0, cx, cy + 40), fill=(80, 200, 255, 35), width=8)
    d.ellipse((cx - 8, cy - 90, cx + 8, cy - 74), fill=(255, 220, 150, 200))