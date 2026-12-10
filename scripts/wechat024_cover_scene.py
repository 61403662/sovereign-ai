"""Bright tech scene: model layers + tuning / LoRA-style adjustment (024 cover)."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter


def draw_datacenter_scene(im: Image.Image) -> None:
    """Alias used by cover renderer."""
    draw_training_adjust_scene(im)


def draw_training_adjust_scene(im: Image.Image) -> None:
    w, h = im.size
    px = im.load()
    # 明亮电离背景：上浅下深，整体高亮度
    for y in range(h):
        for x in range(w):
            t = y / (h - 1)
            u = x / (w - 1)
            r = int(140 + 80 * (1 - t) + 30 * math.sin(u * math.pi))
            g = int(185 + 60 * (1 - t) + 40 * u)
            b = int(255 - 20 * t)
            px[x, y] = (min(255, r), min(255, g), min(255, b))

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    cx, cy = int(w * 0.58), int(h * 0.48)
    _draw_sunburst(d, cx, cy, w, h)
    _draw_circuit_mesh(d, w, h)
    _draw_layer_stack(d, cx, cy)
    _draw_tune_console(d, cx - 200, cy + 40)
    _draw_neural_graph(d, cx + 120, cy - 30, w, h)
    _draw_loss_sparkline(d, cx + 80, cy + 95, w)
    _draw_data_streams(d, w, h, cx, cy)

    overlay = overlay.filter(ImageFilter.GaussianBlur(0.35))
    im.paste(overlay, mask=overlay.split()[3])

    bloom = overlay.copy().filter(ImageFilter.GaussianBlur(12))
    im.paste(bloom, mask=bloom.split()[3])

    # 左上留浅区给标题，轻微渐变罩（不压暗）
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(280):
        a = int(35 * (1 - i / 280))
        sd.line([(i, 0), (i, 160)], fill=(255, 255, 255, a))
    im.paste(shade, mask=shade.split()[3])


def _draw_sunburst(d: ImageDraw.ImageDraw, cx: int, cy: int, w: int, h: int) -> None:
    for ang in range(0, 360, 10):
        rad = math.radians(ang)
        x2 = cx + int(math.cos(rad) * max(w, h) * 0.55)
        y2 = cy + int(math.sin(rad) * max(w, h) * 0.35)
        d.line((cx, cy, x2, y2), fill=(255, 255, 255, 28), width=2)
    for r in range(220, 30, -25):
        a = int(15 + (220 - r) * 0.25)
        d.ellipse((cx - r, cy - r // 2, cx + r, cy + r // 2), fill=(100, 200, 255, a))


def _draw_circuit_mesh(d: ImageDraw.ImageDraw, w: int, h: int) -> None:
    random.seed(7)
    pts = [(random.randint(0, w), random.randint(0, h)) for _ in range(24)]
    for i, p1 in enumerate(pts):
        for j, p2 in enumerate(pts):
            if i >= j:
                continue
            dist = math.hypot(p1[0] - p2[0], p1[1] - p2[1])
            if dist < 220:
                a = int(90 * (1 - dist / 220))
                d.line((p1[0], p1[1], p2[0], p2[1]), fill=(0, 140, 255, a), width=2)
    for x, y in pts:
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 160, 60, 200), outline=(255, 255, 255, 220))


def _draw_layer_stack(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    """Weight stack + glowing LoRA top layer (tune metaphor)."""
    layers = [
        ((80, 160, 255), 200),
        ((60, 220, 200), 180),
        ((120, 200, 255), 160),
        ((255, 140, 60), 140),
    ]
    y = cy + 70
    for li, (col, width) in enumerate(layers):
        h_layer = 36
        x0 = cx - width // 2
        y0 = y - h_layer
        glow = 255 if li == 3 else 160
        d.rounded_rectangle((x0 - 2, y0 - 2, x0 + width + 2, y + 2), radius=10, outline=(*col, glow), width=4)
        d.rounded_rectangle((x0, y0, x0 + width, y), radius=8, fill=(*col, 100))
        d.rectangle((x0 + 8, y0 + 8, x0 + width - 8, y - 8), fill=(255, 255, 255, 60))
        # mini weight grid
        for row in range(3):
            for col_i in range(10):
                bx = x0 + 16 + col_i * ((width - 32) // 10)
                by = y0 + 12 + row * 8
                c = 200 if li == 3 else 120
                d.rectangle((bx, by, bx + 6, by + 5), fill=(col[0], col[1], col[2], c + row * 20))
        y -= h_layer + 14
    # 向上调参箭头
    ax = cx + layers[-1][1] // 2 + 24
    d.polygon([(ax, cy - 10), (ax + 14, cy + 30), (ax - 14, cy + 30)], fill=(255, 180, 80, 230))
    d.line((ax, cy + 30, ax, cy + 75), fill=(255, 120, 40, 255), width=4)


def _draw_tune_console(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.rounded_rectangle((x, y, x + 150, y + 150), radius=14, fill=(255, 255, 255, 220), outline=(0, 120, 220, 255), width=3)
    d.rectangle((x + 14, y + 14, x + 80, y + 22), fill=(0, 100, 180, 255))
    vals = (0.55, 0.7, 0.35)
    for i, v in enumerate(vals):
        ly = y + 38 + i * 36
        sx = x + 12
        d.rounded_rectangle((sx, ly + 18, sx + 120, ly + 26), radius=4, fill=(180, 210, 235, 255))
        d.rounded_rectangle((sx, ly + 18, sx + int(120 * v), ly + 26), radius=4, fill=(255, 150, 50, 255))
        d.ellipse((sx + int(120 * v) - 6, ly + 14, sx + int(120 * v) + 6, ly + 30), fill=(255, 255, 255, 255), outline=(255, 140, 40, 255), width=2)


def _draw_neural_graph(d: ImageDraw.ImageDraw, ox: int, oy: int, w: int, h: int) -> None:
    layers_x = [ox, ox + 55, ox + 110, ox + 165]
    nodes = []
    for li, lx in enumerate(layers_x):
        n = 4 if li in (0, 3) else 5
        for j in range(n):
            ny = oy + j * 28
            nodes.append((lx, ny))
            d.ellipse((lx - 8, ny - 8, lx + 8, ny + 8), fill=(0, 160, 255, 220), outline=(255, 255, 255, 255), width=2)
    for i, a in enumerate(nodes):
        for b in nodes[i + 1 :]:
            if abs(a[0] - b[0]) == 55:
                d.line((*a, *b), fill=(80, 200, 255, 90), width=1)


def _draw_loss_sparkline(d: ImageDraw.ImageDraw, ox: int, oy: int, w: int) -> None:
    d.rounded_rectangle((ox, oy, ox + 200, oy + 70), radius=10, fill=(255, 255, 255, 180), outline=(0, 200, 140, 255), width=2)
    pts = []
    for i in range(12):
        t = i / 11
        px = ox + 12 + int(176 * t)
        py = oy + 18 + int(35 * (0.9 - t * 0.75 + 0.1 * math.sin(i * 2)))
        pts.append((px, py))
    for k in range(len(pts) - 1):
        d.line((*pts[k], *pts[k + 1]), fill=(0, 220, 160, 255), width=3)
    d.polygon([(ox + 170, oy + 55), (ox + 186, oy + 45), (ox + 186, oy + 65)], fill=(0, 200, 130, 255))


def _draw_data_streams(d: ImageDraw.ImageDraw, w: int, h: int, cx: int, cy: int) -> None:
    random.seed(3)
    for _ in range(30):
        x0 = random.randint(0, w // 3)
        y0 = random.randint(h // 3, h)
        d.line((x0, y0, cx - 80, cy + 20), fill=(255, 200, 80, 40), width=2)