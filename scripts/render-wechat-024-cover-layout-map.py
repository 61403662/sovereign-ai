"""Layout map for 024 cover (title top-left, series bottom-left)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from wechat024_cover_layout import ZONES, W, H
from wechat024_cover_scene import draw_datacenter_scene

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-cover-layout-map.jpg"


def _font(size: int):
    import os
    from pathlib import Path as P

    for base in (P(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts", P("/mnt/c/Windows/Fonts")):
        p = base / "msyhbd.ttc"
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyhbd.ttc")


def main() -> int:
    im = Image.new("RGB", (W, H), (12, 28, 55))
    draw_datacenter_scene(im)
    d = ImageDraw.Draw(im, "RGBA")
    colors = {
        "title": (255, 200, 80, 120),
        "series": (80, 220, 255, 130),
        "scene": (100, 255, 180, 50),
    }
    d.text((36, 8), "024 封面版式（仅题目左上 + 左下专题标注）", font=_font(20), fill=(255, 255, 255))
    for z in ZONES:
        x1, y1, x2, y2 = z.box
        c = colors.get(z.id, (255, 255, 255, 80))
        d.rounded_rectangle((x1, y1, x2, y2), radius=10, outline=c[:3] + (255,), width=3, fill=c)
        d.text((x1 + 10, y1 + 10), z.label, font=_font(18), fill=(255, 255, 255))
    im.convert("RGB").save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())