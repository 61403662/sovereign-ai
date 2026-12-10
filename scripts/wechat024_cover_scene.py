"""Procedural datacenter / hologram background for 024 cover (1200×512)."""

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
            base = int(8 + 18 * t)
            r = base + int(6 * (1 - u))
            g = base + 12 + int(8 * t)
            b = int(28 + 45 * (1 - t) + 20 * u)
            px[x, y] = (min(255, r), min(255, g), min(255, b))

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    cx, cy = w // 2, int(h * 0.42)
    for i in range(80):
        ang = random.uniform(0, math.pi * 2)
        dist = random.uniform(60, 280)
        x = int(cx + math.cos(ang) * dist)
        y = int(cy + math.sin(ang) * dist * 0.5)
        a = random.randint(30, 90)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(100, 200, 255, a))

    _draw_aisle_racks(d, w, h)
    _draw_floor_grid(d, w, h)
    _draw_hologram(d, cx, cy)
    _draw_light_streaks(d, w, h)

    overlay = overlay.filter(ImageFilter.GaussianBlur(0.6))
    im.paste(overlay, mask=overlay.split()[3])

    vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    for i in range(40):
        a = int(i * 3.2)
        vd.rectangle((i, i, w - i, h - i), outline=(0, 0, 0, a), width=2)
    vd.rectangle((0, 0, w, h), fill=(0, 10, 25, 70))
    im.paste(vignette, mask=vignette.split()[3])


def _draw_aisle_racks(d: ImageDraw.ImageDraw, w: int, h: int) -> None:
    random.seed(24)
    for side in (-1, 1):
        for i in range(7):
            px = w // 2 + side * (180 + i * 58)
            top = int(h * 0.12) + i * 6
            bot = h - int(h * 0.08)
            rw = 46 + (i % 3) * 6
            d.rounded_rectangle((px, top, px + rw, bot), radius=4, fill=(12, 22, 38, 200), outline=(40, 100, 160, 160), width=1)
            for row in range(8):
                ly = top + 24 + row * ((bot - top - 40) // 8)
                col = (60, 180, 255) if row % 3 == 0 else (30, 90, 140)
                d.line((px + 6, ly, px + rw - 6, ly), fill=(*col, 180), width=2)
            if i % 2 == 0:
                d.ellipse((px + rw // 2 - 4, top + 10, px + rw // 2 + 4, top + 18), fill=(255, 180, 80, 200))


def _draw_floor_grid(d: ImageDraw.ImageDraw, w: int, h: int) -> None:
    vp_x, vp_y = w // 2, int(h * 0.35)
    for i in range(1, 14):
        t = i / 13
        y = int(vp_y + (h - vp_y) * t * 1.05)
        spread = int(80 + 420 * t * t)
        d.line((vp_x - spread, y, vp_x + spread, y), fill=(50, 120, 200, int(40 + 30 * t)), width=1)
    for i in range(-6, 7):
        x = vp_x + i * 70
        d.line((vp_x, vp_y, x, h + 20), fill=(40, 100, 180, 35), width=1)


def _draw_hologram(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    for r in range(120, 20, -15):
        a = int(12 + (120 - r) * 0.4)
        d.ellipse((cx - r, cy - r // 2, cx + r, cy + r // 2), outline=(80, 200, 255, a), width=2)
    body = [
        (cx, cy - 55),
        (cx - 28, cy - 10),
        (cx - 34, cy + 45),
        (cx - 12, cy + 45),
        (cx - 12, cy + 5),
        (cx + 12, cy + 5),
        (cx + 12, cy + 45),
        (cx + 34, cy + 45),
        (cx + 28, cy - 10),
    ]
    d.polygon(body, fill=(60, 180, 255, 90), outline=(120, 230, 255, 200))
    d.ellipse((cx - 18, cy - 72, cx + 18, cy - 38), fill=(100, 210, 255, 100), outline=(180, 240, 255, 220))
    d.line((cx - 80, cy + 20, cx - 35, cy + 5), fill=(100, 220, 255, 150), width=2)
    d.line((cx + 80, cy + 20, cx + 35, cy + 5), fill=(100, 220, 255, 150), width=2)


def _draw_light_streaks(d: ImageDraw.ImageDraw, w: int, h: int) -> None:
    for y in range(int(h * 0.5), h, 12):
        d.line((0, y, w, y + 8), fill=(20, 60, 100, 18), width=1)