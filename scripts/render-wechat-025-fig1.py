"""Fig1 · 025 section 1 — five adjustment layers (replaces markdown table)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from wechat024_figure_util import (
    FS_BODY,
    FS_SMALL,
    FS_SUB,
    FS_TITLE,
    PAD,
    TEXT_BODY,
    TEXT_MUTED,
    TEXT_SUB,
    TEXT_TITLE,
    content_width,
    draw_wrapped,
    font,
    new_figure,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-025-fig1.jpg"

# (badge, title, 改什么, 靠什么, 怎么验, accent RGB)
ROWS = [
    (
        "A·例1",
        "re-ingest\n补索引",
        "Chroma 里的文档切块（向量索引）",
        "检索到 md + 文末引用",
        "ingest-status、RAG 有来源",
        (70, 210, 255),
    ),
    (
        "A/C·例2",
        "拒答阈",
        "离题时是否还调 chat（rag_max_distance）",
        "证据不够就明说不知道",
        "L7、全量 eval 防误伤",
        (165, 130, 255),
    ),
    (
        "B·例3",
        "SQL\n路由",
        "走哪条路、查哪张 BOM 库",
        "SQLite 模板 + 合计",
        "route: sql、fan 26.7",
        (90, 235, 165),
    ),
    (
        "C·例4",
        "配置\n换基座",
        "models.yaml、润色开关、Modelfile",
        "整包 Ollama 或「模板 ± 润色」",
        "health 存档、eval-all",
        (255, 190, 95),
    ),
    (
        "D·例5",
        "LoRA\nQLoRA",
        "基座上一小包 adapter（基座多冻结）",
        "生成习惯（可能没有引用）",
        "训前训后 baseline、探针",
        (255, 115, 95),
    ),
]

LANE_W = 118
COL_GAP = 10
LANE_GAP = 22


def _col_width(cw: int) -> int:
    return (cw - LANE_W - LANE_GAP - COL_GAP * 2) // 3


def _measure_row_height(row: tuple, lane_w: int, col_w: int) -> int:
    im = Image.new("RGB", (max(lane_w, col_w * 3 + 40), 520), (0, 0, 0))
    d = ImageDraw.Draw(im)
    _, title, c1, c2, c3, accent = row
    ty = 52
    for line in title.split("\n"):
        ty = draw_wrapped(d, 0, ty, line, lane_w - 6, font(FS_SMALL, True), accent) + 2

    col_end = 14 + 26 + 8
    for txt in (c1, c2, c3):
        end = draw_wrapped(d, 0, 14 + 32, txt, col_w - 12, font(FS_BODY), TEXT_BODY)
        col_end = max(col_end, end + 12)
    return max(ty + 12, col_end, 132)


def main() -> int:
    cw_probe = content_width(PAD + 28)
    col_w = _col_width(cw_probe)
    row_heights = [_measure_row_height(r, LANE_W, col_w) for r in ROWS]
    total_rows = sum(row_heights) + len(ROWS) * 10
    h = PAD + 32 + 50 + 36 + total_rows + 56 + PAD
    im, d, inner = new_figure(h)
    cw = content_width(inner)
    y = PAD + 32

    d.text((inner, y), "五种调整：动的是哪一层", font=font(FS_TITLE, True), fill=TEXT_TITLE)
    y += 50
    d.text(
        (inner, y),
        "对照 024 · 先问：改索引、路由、配置，还是模型权重？",
        font=font(FS_SUB),
        fill=TEXT_SUB,
    )
    y += 40

    headers = ("你改什么", "答对靠什么", "怎么验")
    col_w = _col_width(cw)
    x0 = inner + LANE_W + LANE_GAP

    for ri, row in enumerate(ROWS):
        badge, title, c1, c2, c3, accent = row
        rh = row_heights[ri]
        d.rounded_rectangle((inner, y, inner + cw, y + rh), radius=16, fill=(14, 28, 48), outline=accent, width=3)

        lx = inner + 12
        d.rounded_rectangle((lx, y + 12, lx + LANE_W - 8, y + 12 + 40), radius=10, fill=accent)
        d.text((lx + 8, y + 20), badge, font=font(FS_SMALL, True), fill=(20, 28, 40))

        ty = y + 58
        for line in title.split("\n"):
            ty = draw_wrapped(d, lx, ty, line, LANE_W - 10, font(FS_SMALL, True), accent) + 2

        d.line((x0 - 8, y + 12, x0 - 8, y + rh - 12), fill=(45, 70, 105), width=2)

        cy = y + 14
        for hi, hdr in enumerate(headers):
            cx = x0 + hi * (col_w + COL_GAP)
            d.rounded_rectangle((cx, cy, cx + col_w, cy + 26), radius=6, fill=(30, 52, 82))
            d.text((cx + 8, cy + 4), hdr, font=font(FS_SMALL, True), fill=TEXT_MUTED)
            body = (c1, c2, c3)[hi]
            draw_wrapped(d, cx + 6, cy + 32, body, col_w - 12, font(FS_BODY), TEXT_BODY)

        y += rh + 10

    ly = y + 12
    d.text((inner, ly), "索引 · 库", font=font(FS_SMALL, True), fill=(90, 235, 165))
    d.line((inner + 100, ly + 14, inner + cw - 120, ly + 14), fill=(80, 220, 255), width=4)
    d.polygon(
        [
            (inner + cw - 118, ly + 8),
            (inner + cw - 96, ly + 14),
            (inner + cw - 118, ly + 20),
        ],
        fill=(255, 115, 95),
    )
    d.text((inner + cw - 80, ly), "权重", font=font(FS_SMALL, True), fill=(255, 115, 95))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())