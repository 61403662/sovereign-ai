"""WeChat body figure · 024 — one diagram: means (轻→重) + symptom order (A→D)."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-fig1.jpg"
W, H = 1080, 720

FIG_TITLE = "主权 AI · 调整一览"
MEANS = ["配置", "ingest", "基座", "提示", "LoRA"]
STEPS = [
    ("A", "先 ingest / 索引", "文档没进库、stale、无引用"),
    ("B", "先路由与 SQL", "问价走错路、合计不对"),
    ("C", "配置 · 基座 · 提示", "检索对但口吻/格式漂"),
    ("D", "最后 LoRA", "路由已稳，只收表达"),
]
FOOT = "底线：数字只信库 · 规矩靠索引与引用 · 改动前后用 eval 验收"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(windir) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("Need msyh.ttc")


def _arrow_h(d: ImageDraw.ImageDraw, x: int, y: int, w: int, color: tuple[int, int, int]) -> None:
    d.line((x, y, x + w - 8, y), fill=color, width=3)
    d.polygon([(x + w - 8, y - 5), (x + w, y), (x + w - 8, y + 5)], fill=color)


def _arrow_v(d: ImageDraw.ImageDraw, x: int, y: int, h: int, color: tuple[int, int, int]) -> None:
    d.line((x, y, x, y + h - 8), fill=color, width=3)
    d.polygon([(x - 5, y + h - 8), (x, y + h), (x + 5, y + h - 8)], fill=color)


def main() -> int:
    im = Image.new("RGB", (W, H), (248, 250, 252))
    d = ImageDraw.Draw(im)

    pad = 28
    d.rounded_rectangle((pad, pad, W - pad, H - pad), radius=20, fill=(28, 42, 68), outline=(100, 140, 190), width=3)

    inner = pad + 20
    d.text((inner, pad + 24), FIG_TITLE, font=_font(26, True), fill=(255, 255, 255))

    # —— 手段：轻 → 重（单行） ——
    ly = pad + 72
    d.text((inner, ly), "手段 · 由轻到重", font=_font(16, True), fill=(180, 210, 245))
    row_y = ly + 34
    chip_h = 52
    n = len(MEANS)
    gap = 12
    usable = W - 2 * inner - pad
    chip_w = (usable - gap * (n - 1) - 80) // n
    x = inner
    colors = [(120, 190, 255), (100, 220, 255), (180, 160, 255), (255, 210, 130), (255, 150, 110)]
    for i, (label, col) in enumerate(zip(MEANS, colors)):
        d.rounded_rectangle((x, row_y, x + chip_w, row_y + chip_h), radius=10, fill=(22, 38, 58), outline=col, width=2)
        bb = d.textbbox((0, 0), label, font=_font(15, True))
        tw = bb[2] - bb[0]
        d.text((x + (chip_w - tw) // 2, row_y + 16), label, font=_font(15, True), fill=col)
        if i < n - 1:
            _arrow_h(d, x + chip_w + 2, row_y + chip_h // 2, gap + 6, (200, 215, 235))
        x += chip_w + gap
    rx = x + 8
    d.text((rx, row_y + 14), "轻", font=_font(14, True), fill=(200, 230, 255))
    d.text((inner + usable - 36, row_y + 14), "重", font=_font(14, True), fill=(255, 190, 140))

    div_y = row_y + chip_h + 28
    d.line((inner, div_y, W - inner, div_y), fill=(80, 110, 150), width=2)

    # —— 症状：自上而下（单栏四步，一张图内） ——
    sy = div_y + 20
    d.text((inner, sy), "症状 · 从上往下试（别一跳上 LoRA）", font=_font(16, True), fill=(180, 210, 245))

    step_x = inner + 8
    step_w = W - 2 * inner - 16
    y = sy + 40
    step_h = 86
    step_gap = 14
    badge_colors = [(80, 200, 255), (120, 255, 200), (255, 200, 120), (255, 140, 110)]

    for i, (letter, title, hint) in enumerate(STEPS):
        col = badge_colors[i]
        d.rounded_rectangle((step_x, y, step_x + step_w, y + step_h), radius=12, fill=(18, 32, 52), outline=col, width=2)
        d.ellipse((step_x + 14, y + 22, step_x + 52, y + 60), fill=col)
        d.text((step_x + 26, y + 30), letter, font=_font(16, True), fill=(22, 38, 55))
        d.text((step_x + 64, y + 20), title, font=_font(17, True), fill=(245, 248, 255))
        d.text((step_x + 64, y + 48), hint, font=_font(14), fill=(170, 195, 225))
        if i < len(STEPS) - 1:
            ax = step_x + 32
            _arrow_v(d, ax, y + step_h + 2, step_gap + 4, (190, 205, 225))
        y += step_h + step_gap

    fy = H - pad - 44
    d.text((inner, fy), FOOT, font=_font(14, True), fill=(210, 225, 245))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())