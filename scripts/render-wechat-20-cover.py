"""AI-20 WeChat cover — match series layout (1280x720, 3 cards, circuit bg)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-20-cover-v1.jpg"

W, H = 1280, 720
BG_TOP = (8, 18, 38)
BG_BOT = (14, 32, 62)
CYAN = (56, 210, 235)
CYAN_DIM = (30, 120, 150)
WHITE = (245, 248, 252)
MUTED = (160, 175, 195)
CARD_FILL = (12, 28, 52)
CARD_BORDER = (45, 170, 200)
ACCENT_LINE = (50, 140, 175)


def _fonts() -> tuple:
    regular = "/mnt/c/Windows/Fonts/msyh.ttc"
    bold = "/mnt/c/Windows/Fonts/msyhbd.ttc"
    if not Path(regular).is_file():
        raise SystemExit("Need msyh.ttc (WSL /mnt/c/Windows/Fonts or Windows)")
    return (
        ImageFont.truetype(bold, 58, index=0),
        ImageFont.truetype(bold, 36, index=0),
        ImageFont.truetype(regular, 22, index=0),
        ImageFont.truetype(regular, 18, index=0),
        ImageFont.truetype(bold, 20, index=0),
    )


def _gradient_bg() -> Image.Image:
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


def _circuit_overlay(d: ImageDraw.ImageDraw) -> None:
    """Corner circuit traces (series-style)."""
    def corner(cx: int, cy: int, flip_x: int, flip_y: int) -> None:
        for i in range(14):
            x0 = cx + flip_x * (20 + i * 18)
            y0 = cy + flip_y * (15 + (i % 4) * 12)
            x1 = x0 + flip_x * (40 + (i % 3) * 25)
            y1 = y0 + flip_y * (25 - (i % 3) * 8)
            d.line((x0, y0, x1, y1), fill=CYAN_DIM, width=1)
            if i % 2 == 0:
                d.ellipse((x1 - 3, y1 - 3, x1 + 3, y1 + 3), fill=CYAN_DIM)
        for j in range(8):
            bx = cx + flip_x * (60 + j * 32)
            by = cy + flip_y * (80 + j * 14)
            d.rectangle((bx, by, bx + 10, by + 10), outline=CYAN_DIM, width=1)

    corner(0, 0, 1, 1)
    corner(W, 0, -1, 1)
    corner(0, H, 1, -1)
    corner(W, H, -1, -1)
    # soft vignette lines top/bottom
    for x in range(0, W, 48):
        d.line((x, H - 90, x + 24, H - 90), fill=(20, 50, 70), width=1)


def _draw_gear(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color: tuple) -> None:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=2)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        x1 = cx + int((r + 6) * math.cos(rad))
        y1 = cy + int((r + 6) * math.sin(rad))
        x2 = cx + int((r + 14) * math.cos(rad))
        y2 = cy + int((r + 14) * math.sin(rad))
        d.line((x1, y1, x2, y2), fill=color, width=3)


def _draw_doc(d: ImageDraw.ImageDraw, x: int, y: int, color: tuple) -> None:
    d.rounded_rectangle((x, y, x + 36, y + 46), radius=4, outline=color, width=2)
    d.line((x + 8, y + 14, x + 28, y + 14), fill=color, width=2)
    d.line((x + 8, y + 24, x + 24, y + 24), fill=color, width=2)
    d.line((x + 8, y + 34, x + 20, y + 34), fill=color, width=2)


def _draw_braces(d: ImageDraw.ImageDraw, cx: int, cy: int, color: tuple) -> None:
    w, h = 22, 38
    d.arc((cx - w, cy - h // 2, cx, cy + h // 2), 90, 270, fill=color, width=3)
    d.arc((cx, cy - h // 2, cx + w, cy + h // 2), 270, 90, fill=color, width=3)


def _card(
    d: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    icon_fn,
    title: str,
    line2: str,
    line3: str,
    ft: ImageFont.FreeTypeFont,
    fs: ImageFont.FreeTypeFont,
    fr: ImageFont.FreeTypeFont,
) -> None:
    x1, y1, x2, y2 = box
    # glow
    d.rounded_rectangle((x1 - 2, y1 - 2, x2 + 2, y2 + 2), radius=14, outline=(25, 80, 100), width=2)
    d.rounded_rectangle(box, radius=12, fill=CARD_FILL, outline=CARD_BORDER, width=2)
    icon_fn(d, x1 + 28, y1 + 36)
    tx = x1 + 88
    d.text((tx, y1 + 22), title, font=fs, fill=WHITE)
    d.text((tx, y1 + 58), line2, font=fr, fill=CYAN)
    d.text((tx, y1 + 86), line3, font=fr, fill=MUTED)


def main() -> int:
    f_title, f_sub, f_card, f_small, f_tag = _fonts()
    im = _gradient_bg()
    d = ImageDraw.Draw(im)
    _circuit_overlay(d)

    # title block
    title_main = "主权 "
    title_accent = "AI-20"
    bbox = d.textbbox((0, 0), title_main, font=f_title)
    tw_main = bbox[2] - bbox[0]
    bbox2 = d.textbbox((0, 0), title_accent, font=f_title)
    tw_acc = bbox2[2] - bbox2[0]
    total_w = tw_main + tw_acc
    tx = (W - total_w) // 2
    ty = 118
    d.text((tx, ty), title_main, font=f_title, fill=WHITE)
    d.text((tx + tw_main, ty), title_accent, font=f_title, fill=CYAN)

    sub = "配置即边界 · health 看见什么"
    sb = d.textbbox((0, 0), sub, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (W - sw) // 2
    sy = ty + 72
    d.text((sx, sy), sub, font=f_sub, fill=WHITE)

    line_y = sy + 52
    d.line((W // 2 - 120, line_y, W // 2 + 120, line_y), fill=ACCENT_LINE, width=2)
    d.ellipse((W // 2 - 4, line_y - 4, W // 2 + 4, line_y + 4), fill=CYAN)

    card_y1, card_y2 = 268, 418
    gap = 24
    cw = (W - 2 * 80 - 2 * gap) // 3
    x0 = 80
    boxes = [
        (x0, card_y1, x0 + cw, card_y2),
        (x0 + cw + gap, card_y1, x0 + 2 * cw + gap, card_y2),
        (x0 + 2 * (cw + gap), card_y1, x0 + 3 * cw + 2 * gap, card_y2),
    ]

    def gear_icon(draw: ImageDraw.ImageDraw, ix: int, iy: int) -> None:
        _draw_gear(draw, ix + 18, iy + 18, 16, CYAN)

    def doc_icon(draw: ImageDraw.ImageDraw, ix: int, iy: int) -> None:
        _draw_doc(draw, ix, iy - 4, CYAN)

    def brace_icon(draw: ImageDraw.ImageDraw, ix: int, iy: int) -> None:
        _draw_braces(draw, ix + 20, iy + 18, CYAN)

    _card(
        d, boxes[0], gear_icon,
        "config 从哪读",
        "models.yaml · rag.yaml",
        "models_config_from_example",
        f_title, f_card, f_small,
    )
    _card(
        d, boxes[1], doc_icon,
        "同一份 JSON",
        "/health · health.cmd",
        "CLI 与 serve 不漂移",
        f_title, f_card, f_small,
    )
    _card(
        d, boxes[2], brace_icon,
        "生效边界",
        "BOM · manifest · env_*",
        "只答「边界是什么」",
        f_title, f_card, f_small,
    )

    # footer shield + tagline
    fy = 468
    d.rounded_rectangle((W // 2 - 280, fy, W // 2 + 280, fy + 52), radius=26, fill=(10, 35, 55), outline=CYAN_DIM, width=1)
    shield_x = W // 2 - 250
    d.polygon(
        [(shield_x, fy + 14), (shield_x + 18, fy + 10), (shield_x + 36, fy + 14),
         (shield_x + 36, fy + 32), (shield_x + 18, fy + 42), (shield_x, fy + 32)],
        outline=CYAN,
        fill=(20, 55, 75),
    )
    d.text((shield_x + 48, fy + 14), "改 config 先 health · 不替代 eval", font=f_tag, fill=WHITE)

    d.text((W // 2 - 200, H - 42), "主权、可控、可验证的 AI 知识体系", font=f_small, fill=MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())