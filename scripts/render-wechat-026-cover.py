"""WeChat cover · 026 — AI-15 series layout; title top-left, tag bottom-right."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import ImageDraw

from wechat15_cover_style import (
    ACCENT_LINE,
    CYAN,
    CYAN_DIM,
    H,
    SUB,
    W,
    WHITE,
    dashed_connector,
    dot_matrix,
    draw_database,
    draw_layers,
    font,
    gradient_bg,
    title_block_ai15,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-026-cover-v1.jpg"

GREEN = (88, 230, 170)
ORANGE = (255, 158, 88)
ORANGE_DIM = (200, 110, 60)


def _grid_glow(d: ImageDraw.ImageDraw) -> None:
    for x in range(520, W, 56):
        d.line((x, 120, x, H - 80), fill=(28, 58, 95), width=1)
    for y in range(140, H - 60, 56):
        d.line((500, y, W - 24, y), fill=(28, 58, 95), width=1)


def _draw_chip_orange(d: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0) -> None:
    s = scale
    half = int(40 * s)
    d.rounded_rectangle(
        (cx - half, cy - half, cx + half, cy + half),
        radius=8,
        outline=ORANGE,
        width=4,
    )
    inner = int(26 * s)
    d.rectangle(
        (cx - inner, cy - inner, cx + inner, cy + inner),
        outline=ORANGE_DIM,
        width=2,
    )
    for i in range(-2, 3):
        px = cx + i * int(13 * s)
        d.line((px, cy - half - int(10 * s), px, cy - half), fill=ORANGE, width=3)
        d.line((px, cy + half, px, cy + half + int(10 * s)), fill=ORANGE, width=3)
        py = cy + i * int(13 * s)
        d.line((cx - half - int(10 * s), py, cx - half, py), fill=ORANGE, width=3)
        d.line((cx + half, py, cx + half + int(10 * s), py), fill=ORANGE, width=3)


def _draw_route_hub(d: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    d.rounded_rectangle((cx - 56, cy - 30, cx + 56, cy + 30), radius=14, outline=CYAN, width=3)
    f = font(22)
    label = "route"
    bb = d.textbbox((0, 0), label, font=f)
    tw = bb[2] - bb[0]
    d.text((cx - tw // 2, cy - 14), label, font=f, fill=WHITE)
    for angle_deg in (-120, 0, 120):
        rad = math.radians(angle_deg - 90)
        x2 = cx + int(160 * math.cos(rad))
        y2 = cy + int(130 * math.sin(rad))
        dashed_connector(d, cx, cy + 24, x2, y2 - 30)


def _draw_three_sources_scene(d: ImageDraw.ImageDraw) -> None:
    """Right half: ask hub → 库 / 索引 / 权重 (article theme)."""
    hub_x, hub_y = 900, 200
    _draw_route_hub(d, hub_x, hub_y)

    nodes: list[tuple[int, int, str, tuple[int, int, int]]] = [
        (680, 430, "库", CYAN),
        (900, 480, "索引", GREEN),
        (1120, 430, "权重", ORANGE),
    ]
    icons = [draw_database, draw_layers, _draw_chip_orange]
    fl = font(24)
    for (nx, ny, label, col), icon_fn in zip(nodes, icons):
        dashed_connector(d, hub_x, hub_y + 28, nx, ny - 42)
        icon_fn(d, nx, ny)
        bb = d.textbbox((0, 0), label, font=fl)
        tw = bb[2] - bb[0]
        d.text((nx - tw // 2, ny + 52), label, font=fl, fill=col)

    # Citation hint (md vs ?)
    d.rounded_rectangle((1020, 268, 1188, 318), radius=10, outline=GREEN, width=2)
    d.text((1036, 280), "citations?", font=font(20), fill=GREEN)


def _bottom_right_tags(d: ImageDraw.ImageDraw, lines: tuple[str, ...]) -> None:
    y = H - 36
    for line in reversed(lines):
        ft = font(22 if "专题" in line else 20)
        bb = d.textbbox((0, 0), line, font=ft)
        tw = bb[2] - bb[0]
        th = bb[3] - bb[1]
        d.text((W - 40 - tw, y - th), line, font=ft, fill=SUB)
        y -= th + 10


def main() -> int:
    im = gradient_bg()
    d = ImageDraw.Draw(im)
    dot_matrix(d, W - 400, 160, 18, 24, 16)
    dot_matrix(d, W - 180, 360, 8, 12, 16)
    _grid_glow(d)

    title_block_ai15(
        d,
        headline="主权AI：答案从哪来",
        subtitle="私有库 · 索引 · 权重 — 接 025",
        align="left",
        head_size=50,
        sub_size=28,
    )

    # Diagram panel (right); keep clear of top-left title block
    panel_top = 168
    d.rounded_rectangle((480, panel_top, W - 32, H - 92), radius=20, outline=ACCENT_LINE, width=2)
    d.rectangle((482, panel_top + 2, W - 34, H - 94), fill=(8, 28, 55))
    _draw_three_sources_scene(d)
    _bottom_right_tags(
        d,
        (
            "主权AI-专题篇",
            "026 · route · 引用 · 探针",
        ),
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())