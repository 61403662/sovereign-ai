"""Fig1 · 024 section 2 — means list (mobile-readable, full-width rows)."""

from __future__ import annotations

from pathlib import Path

from wechat024_figure_util import (
    CYAN,
    FS_BODY,
    FS_HEAD,
    FS_SMALL,
    FS_SUB,
    FS_TITLE,
    ORANGE,
    PAD,
    TEXT_BODY,
    TEXT_SUB,
    TEXT_TITLE,
    content_width,
    draw_wrapped,
    font,
    new_figure,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-fig1.jpg"

ROWS = [
    ("配置与开关", "模型 / RAG 配置、环境变量", "换模型、拒答阈、SQL 口语润色"),
    ("RAG / ingest", "文档入库与重索引", "新规程、计划稿、样例扩写"),
    ("基座替换", "本机具名 tag 模型", "更强中文、更长上下文"),
    ("提示固定", "Modelfile / system", "格式、称呼、拒绝套话"),
    ("LoRA / QLoRA", "适配器权重", "检索与路由已对，收口吻"),
]
ROW_H = 128
LABEL_W = 220


def main() -> int:
    h = PAD + 28 + 52 + 40 + len(ROWS) * (ROW_H + 14) + 48 + PAD
    im, d, inner = new_figure(h)
    cw = content_width(inner)
    y = PAD + 28
    d.text((inner, y), "图1 · 调整手段（由轻到重）", font=font(FS_TITLE, True), fill=TEXT_TITLE)
    y += 52
    d.text((inner, y), "少动权重，多动可核对配置", font=font(FS_SUB), fill=TEXT_SUB)
    y += 44

    for ri, (name, what, scene) in enumerate(ROWS):
        d.rounded_rectangle((inner, y, inner + cw, y + ROW_H), radius=14, fill=(16, 30, 50), outline=CYAN if ri < 4 else ORANGE, width=3)
        d.text((inner + 16, y + 16), name, font=font(FS_HEAD, True), fill=ORANGE if ri == 4 else CYAN)
        tx = inner + LABEL_W
        tw = cw - LABEL_W - 16
        d.text((tx, y + 14), "动什么", font=font(FS_SMALL, True), fill=TEXT_SUB)
        y1 = draw_wrapped(d, tx, y + 40, what, tw, font(FS_BODY), TEXT_BODY)
        d.text((tx, y1 + 4), "场景", font=font(FS_SMALL, True), fill=TEXT_SUB)
        draw_wrapped(d, tx, y1 + 30, scene, tw, font(FS_BODY), TEXT_BODY)
        y += ROW_H + 14

    ly = y + 8
    d.text((inner, ly + 4), "轻", font=font(FS_SUB, True), fill=CYAN)
    d.line((inner + 40, ly + 16, inner + cw - 48, ly + 16), fill=CYAN, width=3)
    d.polygon([(inner + cw - 46, ly + 10), (inner + cw - 28, ly + 16), (inner + cw - 46, ly + 22)], fill=ORANGE)
    d.text((inner + cw - 24, ly + 4), "重", font=font(FS_SUB, True), fill=ORANGE)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())