"""Fig2 · 026 section 2 — three answer sources (engineering view)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from wechat024_figure_util import (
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
OUT = ROOT / "assets" / "sovereign-ai-026-fig2.jpg"

T_TITLE = 40
T_SUB = 26
T_BODY = 24
T_SMALL = 22

LANE_W = 122
COL_GAP = 10
LANE_GAP = 20

# (badge, lane_title, 你看到的, 答据在哪, 怎么核对, accent)
ROWS = [
    (
        "1·库",
        "私有数字\nSQL · BOM",
        "[route: sql]\n合计与库一致（如 26.7）\n文末 BOM / 库引用行",
        "SQLite\n(SOVEREIGN_BOM_DB)\n不是 md，不靠微调记数",
        "eval/fan_qa.jsonl\n看模板段与 data\n价钱只信库",
        (70, 210, 255),
    ),
    (
        "2·索引",
        "私有规程\nRAG",
        "[route: rag]\n文末 md 引用\ndata/raw/…#小节",
        "Chroma 里当前\ningest 的切块\nprompt 里的检索上下文",
        "ingest-status\nmanifest / expected_source\n有引用仍要对题",
        (90, 235, 165),
    ),
    (
        "3·权重",
        "adapter\nLoRA",
        "无单独 route 字段\n仍走 RAG 或 SQL 外壳\n格式/规矩像训过的",
        "Ollama chat 权重\n(基座 + 可选 adapter)\n不可逐条脚注",
        "删文档探针三阶段\n训前训后 baseline\n无引用+专属句→怀疑",
        (255, 115, 95),
    ),
]


def _col_width(cw: int) -> int:
    return (cw - LANE_W - LANE_GAP - COL_GAP * 2) // 3


def _measure_row_height(row: tuple, lane_w: int, col_w: int) -> int:
    im = Image.new("RGB", (max(lane_w, col_w * 3 + 40), 640), (0, 0, 0))
    d = ImageDraw.Draw(im)
    _, title, c1, c2, c3, _accent = row
    ty = 56
    for line in title.split("\n"):
        ty = draw_wrapped(d, 0, ty, line, lane_w - 8, font(T_SMALL, True), (255, 255, 255)) + 4

    hdr_h = 30
    col_end = 16 + hdr_h + 10
    for txt in (c1, c2, c3):
        end = draw_wrapped(d, 0, 16 + hdr_h + 8, txt, col_w - 14, font(T_BODY), TEXT_BODY)
        col_end = max(col_end, end + 16)
    return max(ty + 14, col_end, 140)


def main() -> int:
    inner_probe = PAD + 28
    cw_probe = content_width(inner_probe)
    col_w = _col_width(cw_probe)
    row_heights = [_measure_row_height(r, LANE_W, col_w) for r in ROWS]
    total_rows = sum(row_heights) + len(ROWS) * 12
    h = PAD + 28 + 48 + 40 + total_rows + 44 + PAD

    im, d, inner = new_figure(h)
    cw = content_width(inner)
    col_w = _col_width(cw)
    x0 = inner + LANE_W + LANE_GAP
    y = PAD + 28

    d.text((inner, y), "三种来源 · 工程上长什么样", font=font(T_TITLE, True), fill=TEXT_TITLE)
    y += 48
    d.text(
        (inner, y),
        "route 与引用是线索 · 不能单靠「无引用」就判权重",
        font=font(T_SUB),
        fill=TEXT_SUB,
    )
    y += 40

    headers = ("你看到的", "答据在哪", "怎么核对")

    for ri, row in enumerate(ROWS):
        badge, title, c1, c2, c3, accent = row
        rh = row_heights[ri]
        d.rounded_rectangle((inner, y, inner + cw, y + rh), radius=16, fill=(14, 28, 48), outline=accent, width=3)

        lx = inner + 12
        d.rounded_rectangle((lx, y + 12, lx + LANE_W - 6, y + 12 + 42), radius=10, fill=accent)
        d.text((lx + 10, y + 22), badge, font=font(T_SMALL, True), fill=(20, 28, 40))

        ty = y + 62
        for line in title.split("\n"):
            ty = draw_wrapped(d, lx, ty, line, LANE_W - 10, font(T_SMALL, True), accent) + 2

        d.line((x0 - 8, y + 12, x0 - 8, y + rh - 12), fill=(45, 70, 105), width=2)

        cy = y + 16
        for hi, hdr in enumerate(headers):
            cx = x0 + hi * (col_w + COL_GAP)
            d.rounded_rectangle((cx, cy, cx + col_w, cy + 28), radius=6, fill=(30, 52, 82))
            d.text((cx + 8, cy + 5), hdr, font=font(T_SMALL, True), fill=TEXT_MUTED)
            body = (c1, c2, c3)[hi]
            draw_wrapped(d, cx + 8, cy + 36, body, col_w - 16, font(T_BODY), TEXT_BODY)

        y += rh + 12

    foot_y = y + 8
    d.rounded_rectangle(
        (inner, foot_y, inner + cw, foot_y + 36),
        radius=10,
        fill=(18, 38, 62),
        outline=(90, 180, 230),
        width=2,
    )
    d.text(
        (inner + 12, foot_y + 9),
        "embed 只服务检索 · adapter 通常只挂在 chat 生成",
        font=font(T_SMALL),
        fill=TEXT_MUTED,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())