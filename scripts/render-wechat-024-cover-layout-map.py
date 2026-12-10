"""Layout map for 024 cover — zone labels for editors (not for WeChat publish)."""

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
    im = Image.new("RGB", (W, H), (8, 16, 32))
    draw_datacenter_scene(im)
    d = ImageDraw.Draw(im, "RGBA")
    colors = {
        "brand": (255, 180, 80, 120),
        "tag": (255, 120, 180, 120),
        "center": (100, 255, 200, 60),
        "sub": (80, 200, 255, 130),
        "title": (255, 220, 100, 130),
        "chips": (180, 140, 255, 130),
    }
    f_label = _font(20)
    f_small = _font(16)

    d.text((36, 8), "024 封面 · 文字版式地图（勿作公众号头图）", font=_font(22), fill=(255, 255, 255))

    for z in ZONES:
        x1, y1, x2, y2 = z.box
        col = colors.get(z.id, (255, 255, 255, 80))
        d.rounded_rectangle((x1, y1, x2, y2), radius=10, outline=col[:3] + (255,), width=3, fill=col)
        d.text((x1 + 10, y1 + 8), f"{z.id.upper()}", font=f_label, fill=(255, 255, 255))
        d.text((x1 + 10, y1 + 34), z.label, font=f_small, fill=(240, 248, 255))

    im.convert("RGB").save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())