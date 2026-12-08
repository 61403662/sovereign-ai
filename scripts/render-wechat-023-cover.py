"""WeChat cover · ESR Huang / two futures (023).

Output: assets/sovereign-ai-023-cover-v1.jpg (1200x512) → prepare-wechat-images.py 023
"""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-023-cover-v1.jpg"
W, H = 1200, 512

TITLE_L1 = "你更愿意生活在"
TITLE_L2 = "哪种未来？"
SUB = "ESR · 黄仁勋与开放 AI 产业链全文译"
BRAND = "主权 AI 专题"

NAVY = (8, 16, 36)
CYAN = (72, 235, 255)
CYAN_SOFT = (40, 160, 200)
WHITE = (252, 253, 255)
SUB_GRAY = (186, 202, 220)
ORANGE = (255, 168, 72)
RED_DIM = (180, 70, 85)
CARD_A = (32, 18, 38)
CARD_B = (12, 32, 48)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _bg() -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY)
    px = im.load()
    for y in range(H):
        for x in range(W):
            dx, dy = x - W * 0.72, y - H * 0.45
            glow = max(0, 1.0 - math.hypot(dx, dy) / 420) * 0.35
            r = int(NAVY[0] + glow * 20)
            g = int(NAVY[1] + glow * 55)
            b = int(NAVY[2] + glow * 80)
            px[x, y] = (r, g, b)
    return im


def _grid_overlay(base: Image.Image) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(0, W, 32):
        d.line((x, 0, x, H), fill=(50, 90, 120, 35))
    for y in range(0, H, 32):
        d.line((0, y, W, y), fill=(50, 90, 120, 35))
    base.paste(layer, mask=layer.split()[3])


def _glow_blob(base: Image.Image, cx: int, cy: int, radius: int, color: tuple[int, int, int]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r in range(radius, 0, -4):
        a = int(28 * (r / radius) ** 2)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*color, a))
    layer = layer.filter(ImageFilter.GaussianBlur(6))
    base.paste(layer, mask=layer.split()[3])


def _draw_cloud_lock(d: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
  d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=16, fill=CARD_A, outline=RED_DIM, width=2)
  cx, cy = x0 + w // 2, y0 + h // 2 - 12
  for ox in (-38, 0, 32):
    d.ellipse((cx + ox - 28, cy - 18, cx + ox + 28, cy + 22), fill=(55, 35, 65))
  d.rectangle((cx - 36, cy + 8, cx + 36, cy + 28), fill=(55, 35, 65))
  # lock
  lx, ly = cx - 16, cy + 22
  d.rounded_rectangle((lx, ly, lx + 32, ly + 36), radius=4, fill=(90, 50, 70), outline=RED_DIM, width=2)
  d.arc((lx + 4, ly - 22, lx + 28, ly + 8), 180, 0, fill=RED_DIM, width=3)
  d.text((x0 + 20, y0 + h - 44), "垄断订阅 · 云端锁定", font=_font(17, True), fill=(220, 160, 170))
  d.text((x0 + 20, y0 + h - 24), "昂贵 · 口径不可核对", font=_font(14), fill=SUB_GRAY)


def _draw_local_mesh(d: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int) -> None:
  d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=16, fill=CARD_B, outline=CYAN, width=2)
  cx, cy = x0 + w // 2, y0 + h // 2 - 8
  d.rounded_rectangle((cx - 42, cy - 28, cx + 42, cy + 32), radius=6, fill=(18, 55, 78), outline=CYAN_SOFT, width=2)
  d.rectangle((cx - 36, cy + 24, cx + 36, cy + 30), fill=CYAN_SOFT)
  for a in range(0, 360, 72):
    rad = math.radians(a)
    nx = cx + int(math.cos(rad) * 78)
    ny = cy + int(math.sin(rad) * 62)
    d.line((cx, cy, nx, ny), fill=CYAN_SOFT, width=2)
    d.ellipse((nx - 10, ny - 10, nx + 10, ny + 10), outline=ORANGE, width=2)
  d.text((x0 + 20, y0 + h - 44), "开放权重 · 本机部署", font=_font(17, True), fill=CYAN)
  d.text((x0 + 20, y0 + h - 24), "廉价 · 私有「机器人」", font=_font(14), fill=SUB_GRAY)


def main() -> int:
  base = _bg().convert("RGBA")
  _grid_overlay(base)
  _glow_blob(base, 920, 256, 200, (30, 140, 200))
  _glow_blob(base, 640, 280, 120, (200, 60, 90))

  d = ImageDraw.Draw(base)
  # left text panel
  d.rounded_rectangle((28, 28, 548, 484), radius=18, fill=(12, 20, 38, 242), outline=(255, 255, 255, 55), width=1)
  d.line((52, 200, 240, 200), fill=ORANGE, width=3)

  f1, f2, fs, fm = _font(34, True), _font(50, True), _font(20, True), _font(18, True)
  d.text((52, 52), TITLE_L1, font=f1, fill=WHITE)
  d.text((52, 96), TITLE_L2, font=f2, fill=ORANGE)
  d.text((52, 218), SUB, font=fs, fill=CYAN)
  d.text((52, 448), BRAND, font=fm, fill=(255, 228, 170))

  # vs divider
  mx = 580
  d.line((mx, 80, mx, H - 80), fill=(80, 120, 150), width=2)
  d.ellipse((mx - 26, H // 2 - 26, mx + 26, H // 2 + 26), fill=(20, 40, 62), outline=CYAN, width=2)
  d.text((mx - 11, H // 2 - 18), "?", font=_font(32, True), fill=WHITE)

  _draw_cloud_lock(d, 612, 96, 268, 320)
  _draw_local_mesh(d, 900, 96, 268, 320)

  OUT.parent.mkdir(parents=True, exist_ok=True)
  base.convert("RGB").save(OUT, "JPEG", quality=94, optimize=True)
  print(f"Wrote {OUT}")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())