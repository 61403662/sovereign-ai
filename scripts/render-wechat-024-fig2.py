"""Fig2 · 024 section 3 — symptom order A→D (large type)."""

from __future__ import annotations

from pathlib import Path

from wechat024_figure_util import (
    FS_BODY,
    FS_SMALL,
    FS_SUB,
    FS_TITLE,
    ORANGE,
    PAD,
    TEXT_BODY,
    TEXT_TITLE,
    content_width,
    draw_wrapped,
    font,
    new_figure,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-fig2.jpg"

STEPS = [
    ("A", "先 RAG / ingest（别动权重）", (80, 200, 255), [
        "stale_on_disk 或文档未入库",
        "无引用、像胡编",
        "新文档：补库 → re-ingest → 验收",
    ]),
    ("B", "先路由与 SQL（仍别动权重）", (120, 255, 200), [
        "问价却走 RAG；复合答未拆开",
        "合计不对：查 BOM 路径与 health",
    ]),
    ("C", "先配置 / 换基座 / 提示", (255, 200, 120), [
        "SQL 答可读性差：口语润色开关",
        "换具名 tag 模型；Modelfile 固定话术",
    ]),
    ("D", "最后才考虑 LoRA", (255, 140, 110), [
        "检索与路由已稳，只收口吻/格式",
        "训前训后 eval-all；价钱绝不能编",
    ]),
]

SKIP = "勿微调：背表背价 · 无 jsonl 回归 · 权重不在本机"


def _arrow_v(d, x: int, y0: int, y1: int) -> None:
    d.line((x, y0, x, y1 - 10), fill=(220, 230, 245), width=4)
    d.polygon([(x - 7, y1 - 10), (x, y1), (x + 7, y1 - 10)], fill=ORANGE)


def main() -> int:
    step_h = 152
    gap = 20
    h = PAD + 28 + 56 + 40 + len(STEPS) * (step_h + gap) + 64 + PAD
    im, d, inner = new_figure(h)
    cw = content_width(inner)
    y = PAD + 28
    d.text((inner, y), "图2 · 按症状开调整", font=font(FS_TITLE, True), fill=TEXT_TITLE)
    y += 56
    d.text((inner, y), "从上往下试 · 不要一跳就上 LoRA", font=font(FS_SUB, True), fill=ORANGE)
    y += 44

    ax = inner + 44
    for i, (letter, title, col, bullets) in enumerate(STEPS):
        d.rounded_rectangle((inner, y, inner + cw, y + step_h), radius=16, fill=(14, 28, 48), outline=col, width=3)
        d.ellipse((inner + 18, y + 48, inner + 62, y + 92), fill=col)
        d.text((inner + 32, y + 58), letter, font=font(FS_SUB, True), fill=(20, 35, 50))
        d.text((inner + 76, y + 18), title, font=font(FS_BODY, True), fill=TEXT_TITLE)
        by = y + 52
        bw = cw - 88
        for b in bullets:
            by = draw_wrapped(d, inner + 76, by, "· " + b, bw, font(FS_BODY), TEXT_BODY, line_gap=6) + 4
        if i < len(STEPS) - 1:
            _arrow_v(d, ax, y + step_h + 2, y + step_h + gap + 2)
        y += step_h + gap

    d.rounded_rectangle((inner, y + 10, inner + cw, y + 56), radius=12, fill=(55, 28, 38), outline=(255, 130, 150), width=3)
    d.text((inner + 20, y + 26), SKIP, font=font(FS_SMALL, True), fill=(255, 220, 228))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())