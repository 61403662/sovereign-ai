"""WeChat cover · 025 sovereign adjust examples (follows 024)."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-025-cover-v1.jpg"
W, H = 1200, 512

TITLE_L1 = "四种调整，"
TITLE_L2 = "四个例子"
SUB = "接 024 · eval 问句 walkthrough"
BRAND = "主权 AI 专题"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def main() -> int:
    im = Image.new("RGB", (W, H), (42, 62, 95))
    d = ImageDraw.Draw(im)
    for i, (label, color, x) in enumerate(
        [
            ("① ingest", (100, 220, 255), 520),
            ("② 拒答", (255, 180, 100), 680),
            ("③ SQL", (120, 255, 180), 840),
            ("④ 配置", (255, 220, 240), 1000),
        ]
    ):
        y = 200 + (i % 2) * 20
        d.rounded_rectangle((x, y, x + 150, y + 100), radius=12, outline=color, width=2, fill=(30, 45, 70))
        d.text((x + 16, y + 38), label, font=_font(17, True), fill=color)

    f1, f2, fs = _font(32, True), _font(44, True), _font(17, True)
    d.text((40, 32), TITLE_L1, font=f1, fill=(255, 255, 255))
    d.text((40, 72), TITLE_L2, font=f2, fill=(255, 175, 85))
    d.text((40, 130), SUB, font=fs, fill=(200, 230, 255))
    d.text((40, H - 44), BRAND, font=_font(17, True), fill=(255, 240, 210))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())