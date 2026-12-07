"""Overlay WeChat cover title on a real photo (e.g. Jensen Huang Senate hearing).

Usage (repo root):
  python scripts/render-wechat-022-cover-overlay.py
  python scripts/render-wechat-022-cover-overlay.py path/to/photo.jpg

Default source path:
  assets/source/jensen-huang-senate-2026.jpg
  or ...-cropped.jpg

Output:
  assets/sovereign-ai-022-cover-v1.jpg  (1200x512, then run prepare-wechat-images.py 022)

Photo: use Wikimedia Commons CC-licensed hearing images; credit in wechat-022 production md.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "assets" / "source"
DEFAULTS = (
    SRC_DIR / "jensen-huang-senate-2026.jpg",
    SRC_DIR / "jensen-huang-senate-2026-cropped.jpg",
)
OUT = ROOT / "assets" / "sovereign-ai-022-cover-v1.jpg"
W, H = 1200, 512

TITLE = "开放权重与本机 AI"
SUB = "从一条产业观察看「主权」"
TAG = "主权 AI · 专题"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    import os

    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    bases = (
        Path(windir) / "Fonts",
        Path("/mnt/c/Windows/Fonts"),
        Path("/usr/share/fonts/truetype"),
    )
    for base in bases:
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc (Windows Fonts or install Noto CJK)")


def _pick_source(argv: list[str]) -> Path:
    if len(argv) > 1:
        p = Path(argv[1]).expanduser()
        if p.is_file():
            return p
        raise SystemExit(f"Not found: {p}")
    for p in DEFAULTS:
        if p.is_file():
            return p
    raise SystemExit(
        "No source photo. Save a hearing image to:\n"
        f"  {DEFAULTS[0]}\n"
        "See assets/source/README-wikimedia-hearing-photo.md"
    )


def main() -> int:
    src = _pick_source(sys.argv)
    im = Image.open(src).convert("RGB")
    # cover crop: center, 1200:512 aspect
    target_ar = W / H
    w, h = im.size
    ar = w / h
    if ar > target_ar:
        new_w = int(h * target_ar)
        x0 = (w - new_w) // 2
        im = im.crop((x0, 0, x0 + new_w, h))
    else:
        new_h = int(w / target_ar)
        y0 = (h - new_h) // 2
        im = im.crop((0, y0, w, y0 + new_h))
    im = im.resize((W, H), Image.LANCZOS)

    # darken bottom for text
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(H // 3, H):
        t = (y - H // 3) / (H - H // 3)
        od.line([(0, y), (W, y)], fill=(0, 0, 0, int(180 * t)))
    base = im.convert("RGBA")
    base = Image.alpha_composite(base, overlay)
    d = ImageDraw.Draw(base)

    ft = _font(44, bold=True)
    fs = _font(28, bold=True)
    fm = _font(20)

    d.text((48, H - 200), TAG, font=fm, fill=(120, 210, 235))
    d.text((48, H - 168), TITLE, font=ft, fill=(255, 255, 255))
    d.text((48, H - 110), SUB, font=fs, fill=(200, 235, 255))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT} from {src}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())