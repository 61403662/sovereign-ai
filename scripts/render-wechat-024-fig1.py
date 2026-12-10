"""Fig1 · 024 section 2 — adjustment means table (replaces markdown table)."""

from __future__ import annotations

from pathlib import Path

from wechat024_figure_util import PAD, W, font, new_figure

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-fig1.jpg"

ROWS = [
    ("配置与开关", "模型/RAG 配置、环境变量", "换模型、拒答阈、SQL 口语润色"),
    ("RAG / ingest", "文档入库与重索引", "新规程、计划稿、样例扩写"),
    ("基座替换", "本机具名 tag 模型", "更强中文、更长上下文"),
    ("提示固定", "Modelfile / system", "格式、称呼、拒绝套话"),
    ("LoRA / QLoRA", "适配器权重", "检索与路由已对，收口吻"),
]
COL_W = (W - 56 - 40) // 3
ROW_H = 72
HEADER_H = 48


def main() -> int:
    h = 28 + 20 + 32 + HEADER_H + len(ROWS) * ROW_H + 36 + 28
    im, d, inner = new_figure(h)
    y = PAD + 22
    d.text((inner, y), "图1 · 调整手段（由轻到重）", font=font(24, True), fill=(255, 255, 255))
    y += 38
    d.text((inner, y), "少动权重，多动可核对配置", font=font(15), fill=(180, 210, 245))
    y += 34

    x0 = inner
    headers = ("手段", "动什么", "典型场景")
    for i, htxt in enumerate(headers):
        x = x0 + i * COL_W
        d.rounded_rectangle((x, y, x + COL_W - 6, y + HEADER_H), radius=8, fill=(18, 32, 52), outline=(56, 210, 235), width=2)
        bb = d.textbbox((0, 0), htxt, font=font(16, True))
        tw = bb[2] - bb[0]
        d.text((x + (COL_W - 6 - tw) // 2, y + 14), htxt, font=font(16, True), fill=(56, 210, 235))
    y += HEADER_H

    for ri, (c1, c2, c3) in enumerate(ROWS):
        bg = (22, 38, 58) if ri % 2 == 0 else (18, 34, 54)
        edge = (255, 158, 62) if ri == 4 else (70, 110, 150)
        for ci, cell in enumerate((c1, c2, c3)):
            x = x0 + ci * COL_W
            d.rectangle((x, y, x + COL_W - 6, y + ROW_H), fill=bg, outline=edge if ci == 0 else (50, 80, 110), width=1)
            f = font(15, True) if ci == 0 else font(14)
            pad_x, pad_y = 10, 14
            # simple wrap: split long cell into two lines if needed
            if len(cell) > 14 and ci > 0:
                mid = len(cell) // 2
                for cut in range(mid, len(cell)):
                    if cell[cut] in "、，； ":
                        mid = cut + 1
                        break
                lines = [cell[:mid].strip(), cell[mid:].strip()]
            else:
                lines = [cell]
            ly = pad_y + y
            for line in lines:
                d.text((x + pad_x, ly), line, font=f, fill=(235, 242, 250) if ci == 0 else (190, 205, 225))
                ly += 22
        y += ROW_H

    ly = y + 12
    d.text((inner, ly), "轻", font=font(14, True), fill=(200, 230, 255))
    d.line((inner + 28, ly + 10, W - PAD - 60, ly + 10), fill=(120, 180, 220), width=2)
    d.polygon([(W - PAD - 58, ly + 5), (W - PAD - 42, ly + 10), (W - PAD - 58, ly + 15)], fill=(255, 158, 62))
    d.text((W - PAD - 36, ly), "重", font=font(14, True), fill=(255, 190, 140))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())