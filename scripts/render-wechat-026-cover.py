"""WeChat cover · 026 answer source vs adapter weights (follows 025)."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-026-cover-v1.jpg"
W, H = 1200, 512

TITLE_L1 = "答案从哪来"
TITLE_L2 = "数据 · 索引 · 权重"
SUB = "接 025 · route 与引用"
BRAND = "主权AI - 专题篇"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def main() -> int:
    im = Image.new("RGB", (W, H), (28, 48, 78))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 3):
        a = int(40 + 30 * (x / W))
        d.line((x, 0, x, H), fill=(20 + a // 3, 50 + a // 2, 90 + a))

    labels = [
        ("SQL 库", (100, 200, 255), 200),
        ("RAG 引用", (120, 255, 200), 480),
        ("权重 ?", (255, 170, 90), 760),
    ]
    for text, col, x in labels:
        d.rounded_rectangle((x, 200, x + 200, 310), radius=16, outline=col, width=3)
        d.text((x + 28, 238), text, font=_font(28, True), fill=col)

    d.line((400, 255, 480, 255), fill=(200, 220, 255), width=2)
    d.line((680, 255, 760, 255), fill=(200, 220, 255), width=2)

    d.text((44, 40), "主权 AI", font=_font(40, True), fill=(220, 235, 255))
    d.text((44, 92), TITLE_L1, font=_font(52, True), fill=(255, 255, 255))
    d.text((44, 155), TITLE_L2, font=_font(36, True), fill=(255, 180, 100))
    d.text((44, H - 48), BRAND, font=_font(24), fill=(160, 200, 240))
    d.text((W - 420, H - 42), SUB, font=_font(20), fill=(180, 210, 240))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())