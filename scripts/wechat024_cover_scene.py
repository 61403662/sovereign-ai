"""Bright editorial cover scene — base model orb, LoRA ring, glass weight stack."""

from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFilter

# Palette — bright, restrained (one warm accent)
SKY_TOP = (236, 245, 255)
SKY_MID = (198, 222, 250)
SKY_BOTTOM = (170, 198, 238)
NAVY = (18, 52, 108)
BLUE = (55, 145, 235)
BLUE_SOFT = (120, 190, 255)
WARM = (255, 132, 58)
WARM_SOFT = (255, 190, 130)


def draw_datacenter_scene(im: Image.Image) -> None:
    draw_training_adjust_scene(im)


def draw_training_adjust_scene(im: Image.Image) -> None:
    w, h = im.size
    _paint_sky(im, w, h)
    _paint_title_clearance(im, w, h)

    art = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, cy = int(w * 0.68), int(h * 0.50)
    _draw_hex_field(art, w, h, cx, cy)
    stack_x, stack_y = cx - 118, cy + 38
    _draw_glass_stack(art, stack_x, stack_y)
    _draw_flow_paths(art, stack_x + 90, stack_y - 40, cx + 6, cy + 12)
    _draw_orb_glow(art, cx + 10, cy - 5)
    _draw_lora_orbit(art, cx + 10, cy - 5)
    _draw_loss_ribbon(art, cx - 55, cy + 38, cx + 10, cy + 28)

    art = art.filter(ImageFilter.GaussianBlur(0.45))
    im.paste(art, mask=art.split()[3])

    sharp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _draw_lora_orbit(sharp, cx + 10, cy - 5, emphasis=True)
    _draw_loss_ribbon(sharp, cx - 55, cy + 38, cx + 10, cy + 28, emphasis=True)
    im.paste(sharp, mask=sharp.split()[3])

    _paint_soft_bloom(im, cx, cy)


def _paint_sky(im: Image.Image, w: int, h: int) -> None:
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        if t < 0.55:
            u = t / 0.55
            col = _lerp3(SKY_TOP, SKY_MID, u)
        else:
            u = (t - 0.55) / 0.45
            col = _lerp3(SKY_MID, SKY_BOTTOM, u)
        px[0, y] = col
    grad = strip.resize((w, h))
    im.paste(grad)
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(wash)
    for x in range(0, w, 4):
        u = x / max(w - 1, 1)
        a = int(22 * math.sin(u * math.pi))
        d.line((x, 0, x, h), fill=(255, 255, 255, a))
    im.paste(wash, mask=wash.split()[3])
    tint = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tint)
    td.ellipse((int(w * 0.55), -int(h * 0.35), int(w * 1.15), int(h * 0.85)), fill=(120, 90, 220, 28))
    im.paste(tint, mask=tint.split()[3])


def _paint_title_clearance(im: Image.Image, w: int, h: int) -> None:
    fade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(fade)
    width = int(w * 0.38)
    for x in range(width):
        t = 1 - x / width
        a = int(245 * t**1.45)
        d.line((x, 0, x, h), fill=(255, 255, 255, a))
    im.paste(fade, mask=fade.split()[3])


def _paint_soft_bloom(im: Image.Image, cx: int, cy: int) -> None:
    w, h = im.size
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    for r in range(200, 40, -18):
        a = int(8 + (200 - r) * 0.22)
        d.ellipse((cx - r, cy - r // 2, cx + r, cy + r // 2), fill=(*BLUE_SOFT, a))
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    im.paste(glow, mask=glow.split()[3])


def _draw_hex_field(layer: Image.Image, w: int, h: int, cx: int, cy: int) -> None:
    d = ImageDraw.Draw(layer)
    step = 52
    for y in range(-step, h + step, step):
        for x in range(-step, w + step, step):
            ox = x + (step // 2 if (y // step) % 2 else 0)
            if ox < w * 0.32:
                continue
            dist = math.hypot(ox - cx, y - cy)
            if dist > 340:
                continue
            a = int(26 * (1 - dist / 340))
            _hex_outline(d, ox, y, 22, (*BLUE, a))


def _hex_outline(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill: tuple) -> None:
    pts = []
    for i in range(6):
        ang = math.radians(60 * i - 30)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, outline=fill)


def _draw_glass_stack(layer: Image.Image, ox: int, oy: int) -> None:
    """Isometric sheets — frozen base weights; top sheet = being tuned."""
    d = ImageDraw.Draw(layer)
    sheets = (
        ((100, 165, 230), 0.55),
        ((120, 180, 240), 0.62),
        ((145, 200, 248), 0.72),
        ((255, 150, 80), 0.88),
    )
    w_sheet, h_sheet = 200, 44
    dx, dy = 18, -11
    x, y = ox, oy
    for i, (col, alpha) in enumerate(sheets):
        top = _iso_quad(x, y, w_sheet, h_sheet, dx, dy)
        fill = (*col, int(55 + 35 * alpha))
        d.polygon(top, fill=fill, outline=(*col, int(160 * alpha)))
        # 顶面高光
        if i >= 2:
            hi = _iso_quad(x + 6, y + 4, w_sheet - 18, 10, dx, dy)
            d.polygon(hi, fill=(255, 255, 255, int(50 * alpha)))
        y -= 22
        x += 10
    # 微调方向：极细箭头
    ax = ox + w_sheet + 36
    ay = oy - 66
    d.line((ax, ay + 40, ax, ay + 8), fill=(*WARM, 200), width=3)
    d.polygon([(ax, ay), (ax + 9, ay + 16), (ax - 9, ay + 16)], fill=(*WARM, 230))


def _iso_quad(x: int, y: int, w: int, h: int, dx: int, dy: int) -> list[tuple[float, float]]:
    return [(x, y), (x + w, y), (x + w + dx, y + dy), (x + dx, y + h + dy)]


def _draw_orb_glow(layer: Image.Image, cx: int, cy: int) -> None:
    d = ImageDraw.Draw(layer)
    for r in range(142, 0, -3):
        t = r / 142
        col = _lerp3((25, 95, 205), (220, 238, 255), 1 - t)
        a = int(18 + 200 * (1 - t) ** 1.45)
        d.ellipse((cx - r, cy - int(r * 0.92), cx + r, cy + int(r * 0.92)), fill=(*col, a))
    d.ellipse((cx - 58, cy - 62, cx + 18, cy + 6), fill=(255, 255, 255, 95))
    d.ellipse((cx - 88, cy - 28, cx - 62, cy - 4), fill=(255, 255, 255, 45))
    d.ellipse((cx - 28, cy - 18, cx + 28, cy + 18), fill=(80, 160, 255, 120), outline=(255, 255, 255, 80))


def _draw_lora_orbit(layer: Image.Image, cx: int, cy: int, *, emphasis: bool = False) -> None:
    d = ImageDraw.Draw(layer)
    rx, ry = 132, 46
    start, end = 200, 350
    width = 7 if emphasis else 16
    color = WARM if emphasis else (*WARM, 140)
    _thick_ellipse_arc(d, cx, cy, rx, ry, start, end, color, width)
    if not emphasis:
        _thick_ellipse_arc(d, cx, cy - 2, rx + 10, ry + 5, start + 10, end - 8, (*WARM_SOFT, 110), 26)
    for deg in range(start + 6, end - 6, 14):
        rad = math.radians(deg)
        x = cx + rx * math.cos(rad)
        y = cy + ry * math.sin(rad)
        r = 4 if emphasis else 5
        fill = (255, 240, 220) if emphasis else (255, 255, 255, 200)
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def _thick_ellipse_arc(
    d: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    start_deg: float,
    end_deg: float,
    color: tuple,
    width: int,
) -> None:
    step = 2 if width < 10 else 3
    for deg in range(int(start_deg), int(end_deg), step):
        rad = math.radians(deg)
        x = cx + rx * math.cos(rad)
        y = cy + ry * math.sin(rad)
        r = width / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def _draw_loss_ribbon(
    layer: Image.Image,
    ox: int,
    oy: int,
    tx: int,
    ty: int,
    *,
    emphasis: bool = False,
) -> None:
    """Loss 收敛曲线，终点落到模型球上（无坐标框）。"""
    d = ImageDraw.Draw(layer)
    pts: list[tuple[float, float]] = []
    steps = 22
    for i in range(steps):
        t = i / (steps - 1)
        px = ox + (tx - ox) * t
        wave = 14 * math.sin(i * 0.85) * (1 - t) ** 1.4
        py = oy + (ty - oy) * t + wave
        pts.append((px, py))
    col = (30, 175, 155) if emphasis else (30, 175, 155, 100)
    wline = 3 if emphasis else 6
    for k in range(len(pts) - 1):
        d.line((*pts[k], *pts[k + 1]), fill=col, width=wline)


def _draw_flow_paths(layer: Image.Image, sx: int, sy: int, tx: int, ty: int) -> None:
    d = ImageDraw.Draw(layer)
    for i, lift in enumerate((12, -8, 22)):
        mx = (sx + tx) // 2 + 40
        my = (sy + ty) // 2 + lift
        pts = _bezier_chain(sx, sy, mx, my, tx, ty, n=16)
        a = 70 + i * 25
        for k in range(len(pts) - 1):
            d.line((*pts[k], *pts[k + 1]), fill=(*BLUE_SOFT, a), width=2)


def _bezier_chain(
    x0: float, y0: float, x1: float, y1: float, x2: float, y2: float, *, n: int
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        x = u * u * x0 + 2 * u * t * x1 + t * t * x2
        y = u * u * y0 + 2 * u * t * y1 + t * t * y2
        pts.append((x, y))
    return pts


def _lerp3(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))