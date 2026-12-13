"""Fig3 · 026 section 3 — proxy signals (runbook table as figure)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from wechat024_figure_util import (
    CYAN,
    ORANGE,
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
OUT = ROOT / "assets" / "sovereign-ai-026-fig3.jpg"

T_TITLE = 38
T_SUB = 25
T_BODY = 23
T_SMALL = 21

COL_GAP = 10
STRIPE_W = 8

# (你看到的, 更可能表示, 仍须警惕, accent)
ROWS = [
    (
        "`route: sql`\n+ BOM 引用行",
        "数字来自\n私有库",
        "润色别把 CNY/数字\n润没（eval 关润色断言）",
        (70, 210, 255),
    ),
    (
        "`route: rag`\n+ 有 citations",
        "答据设计为\n索引里的私有 md",
        "文不对题 → 生成漂移\n靠 eval / 人工",
        (90, 235, 165),
    ),
    (
        "`rag_rejected`\n或「未包含…」",
        "没用文档硬答\n（拒答闸）",
        "阈过猛会伤到\n正常 RAG 题",
        (255, 200, 90),
    ),
    (
        "`route: rag`\n无 citations 却答\n已删文档的规矩",
        "高度怀疑\nadapter 记忆",
        "也可能是基座胡编\n→ 探针 + 基座对照",
        (255, 115, 95),
    ),
    (
        "`health` 里\nchat 模型 tag 换了",
        "可能换整模或\n带 adapter 的具名模型",
        "health 尚未单独列\nadapter 目录（改进项）",
        (165, 130, 255),
    ),
]


def _col_width(cw: int) -> int:
    return (cw - 2 * COL_GAP) // 3


def _measure_row_height(c1: str, c2: str, c3: str, col_w: int) -> int:
    im = Image.new("RGB", (col_w * 3 + 40, 520), (0, 0, 0))
    d = ImageDraw.Draw(im)
    hdr_h = 0
    col_end = 14 + hdr_h + 8
    for txt in (c1, c2, c3):
        end = draw_wrapped(d, 0, 14 + hdr_h + 8, txt, col_w - 14, font(T_BODY), TEXT_BODY)
        col_end = max(col_end, end + 16)
    return max(col_end, 96)


def main() -> int:
    inner_probe = PAD + 28
    cw_probe = content_width(inner_probe)
    col_w = _col_width(cw_probe)
    row_heights = [_measure_row_height(a, b, c, col_w) for a, b, c, _ in ROWS]
    total = sum(row_heights) + len(ROWS) * 10
    h = PAD + 26 + 46 + 38 + 32 + total + 40 + PAD

    im, d, inner = new_figure(h)
    cw = content_width(inner)
    col_w = _col_width(cw)
    y = PAD + 26

    d.text((inner, y), "代理信号 · 运维怎么判", font=font(T_TITLE, True), fill=TEXT_TITLE)
    y += 46
    d.text(
        (inner, y),
        "不是模型内省 · 是终端 / API / health 上能看到的项",
        font=font(T_SUB),
        fill=TEXT_SUB,
    )
    y += 38

    headers = ("你看到的", "更可能表示", "仍须警惕")
    for hi, hdr in enumerate(headers):
        cx = inner + hi * (col_w + COL_GAP)
        d.rounded_rectangle((cx, y, cx + col_w, y + 28), radius=6, fill=(30, 52, 82))
        d.text((cx + 10, y + 5), hdr, font=font(T_SMALL, True), fill=TEXT_MUTED)
    y += 32

    for ri, (c1, c2, c3, accent) in enumerate(ROWS):
        rh = row_heights[ri]
        d.rounded_rectangle((inner, y, inner + cw, y + rh), radius=14, fill=(14, 28, 48), outline=(45, 70, 105), width=2)
        d.rounded_rectangle((inner + 4, y + 8, inner + 4 + STRIPE_W, y + rh - 8), radius=4, fill=accent)

        cy = y + 14
        for hi, txt in enumerate((c1, c2, c3)):
            cx = inner + STRIPE_W + 14 + hi * (col_w + COL_GAP)
            draw_wrapped(d, cx, cy, txt, col_w - 16, font(T_BODY), TEXT_BODY)
        y += rh + 10

    foot_y = y + 6
    d.rounded_rectangle(
        (inner, foot_y, inner + cw, foot_y + 34),
        radius=10,
        fill=(18, 38, 62),
        outline=CYAN,
        width=2,
    )
    draw_wrapped(
        d,
        inner + 12,
        foot_y + 8,
        "audit 默认只记 route/ok · 判来源以当次 citations 为准",
        cw - 24,
        font(T_SMALL),
        TEXT_MUTED,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())