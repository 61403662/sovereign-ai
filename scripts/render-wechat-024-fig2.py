"""Fig2 · 024 section 3 — symptom order A→D."""

from __future__ import annotations

from pathlib import Path

from wechat024_figure_util import PAD, W, font, new_figure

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
    d.line((x, y0, x, y1 - 8), fill=(190, 205, 225), width=3)
    d.polygon([(x - 5, y1 - 8), (x, y1), (x + 5, y1 - 8)], fill=(190, 205, 225))


def main() -> int:
    step_h = 118
    gap = 16
    h = PAD + 22 + 40 + 28 + len(STEPS) * (step_h + gap) + 56 + PAD
    im, d, inner = new_figure(h)
    y = PAD + 22
    d.text((inner, y), "图2 · 按症状开调整（从上往下试）", font=font(24, True), fill=(255, 255, 255))
    y += 40
    d.text((inner, y), "不要一跳就上 LoRA", font=font(16, True), fill=(255, 158, 62))
    y += 36

    step_w = W - 2 * inner - 8
    ax = inner + 36
    for i, (letter, title, col, bullets) in enumerate(STEPS):
        d.rounded_rectangle((inner, y, inner + step_w, y + step_h), radius=12, fill=(18, 32, 52), outline=col, width=2)
        d.ellipse((inner + 14, y + 38, inner + 52, y + 76), fill=col)
        d.text((inner + 26, y + 46), letter, font=font(17, True), fill=(22, 38, 55))
        d.text((inner + 64, y + 18), title, font=font(16, True), fill=(245, 248, 255))
        by = y + 44
        for b in bullets:
            d.text((inner + 64, by), "· " + b, font=font(13), fill=(175, 195, 220))
            by += 22
        if i < len(STEPS) - 1:
            _arrow_v(d, ax, y + step_h + 2, y + step_h + gap + 2)
        y += step_h + gap

    d.rounded_rectangle((inner, y + 8, inner + step_w, y + 44), radius=10, fill=(50, 30, 40), outline=(255, 120, 140), width=2)
    d.text((inner + 16, y + 18), SKIP, font=font(14, True), fill=(255, 200, 210))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())