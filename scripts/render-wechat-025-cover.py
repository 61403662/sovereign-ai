"""WeChat cover · 025 — pixel-match AI-15 layout density and type scale."""

from __future__ import annotations

from pathlib import Path

from PIL import ImageDraw

from wechat15_cover_style import (
    W,
    H,
    SUB,
    dot_matrix,
    draw_eval_shield,
    draw_layers,
    font,
    gradient_bg,
    icon_pair_ai15,
    title_block_ai15,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-025-cover-v1.jpg"


def main() -> int:
    im = gradient_bg()
    d = ImageDraw.Draw(im)
    dot_matrix(d, W - 420, 200, 20, 28, 16)
    dot_matrix(d, W - 220, 380, 10, 14, 16)

    text_bottom = title_block_ai15(
        d,
        headline="主权AI：五条调整路径",
        subtitle="接 024 · 本机 walkthrough · eval 13/13",
        align="left",
        head_size=52,
        sub_size=30,
    )
    icon_pair_ai15(
        d,
        text_bottom + 52,
        draw_layers,
        "五条路径",
        draw_eval_shield,
        "walkthrough",
    )

    tag = "主权AI-专题篇"
    ft = font(22)
    bb = d.textbbox((0, 0), tag, font=ft)
    tw = bb[2] - bb[0]
    d.text((W - 36 - tw, H - 44), tag, font=ft, fill=SUB)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())