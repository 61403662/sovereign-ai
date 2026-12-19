"""WeChat cover · 031 — overlay title on AI-generated background.

Layout mirrors the 030 cover exactly: design on a 900px-wide base, then
scale to the source resolution. Title stays in the left negative space
and never overlaps the artwork on the right.
"""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "wechat-ready-031"
SRC = DIR / "cover-bg-v4.png"
OUT = DIR / "cover.jpg"

CYAN = (77, 208, 225)
WHITE = (255, 255, 255)

BASE_W = 900  # 030 cover design base


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    win = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(win) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("font not found")


def main() -> int:
    im = Image.open(SRC).convert("RGB")
    W, H = im.size
    d = ImageDraw.Draw(im)
    s = W / BASE_W

    def px(v: int) -> int:
        return int(v * s)

    left = px(43)

    # Tag: short cyan line + small label (matches 030 top-left)
    top = px(55)
    d.rounded_rectangle((left, top, left + px(40), top + px(4)), radius=px(2), fill=CYAN)
    f_tag = font(px(18), bold=True)
    d.text((left, px(78)), "主权 AI 训练专题", font=f_tag, fill=CYAN)

    # Two-line headline — same size/position as 030, inside left negative space
    f_head = font(px(40), bold=True)
    y = px(112)
    for line in ("单问答对了，", "应用里却 0/2？"):
        d.text((left, y), line, font=f_head, fill=WHITE)
        y += px(50)

    # Bottom-right capsule tag (030 style)
    tag = "主权AI专题（微调）"
    f_t = font(px(16))
    tw = d.textlength(tag, font=f_t)
    pad = px(18)
    bx0 = W - px(43) - tw - pad * 2
    by0 = H - px(56)
    bx1 = W - px(43)
    by1 = H - px(22)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=px(17), fill=(10, 20, 40), outline=CYAN, width=px(2))
    d.text((bx0 + pad, by0 + px(5)), tag, font=f_t, fill=CYAN)

    im.save(OUT, "JPEG", quality=93, optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
