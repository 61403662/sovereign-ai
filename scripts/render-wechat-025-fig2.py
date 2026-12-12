"""Fig2 · 025 section 2 — local walkthrough PASS for five paths (matches fig1 style)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from wechat024_figure_util import (
    FS_BODY,
    FS_HEAD,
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
OUT = ROOT / "assets" / "sovereign-ai-025-fig2.jpg"

# (badge, route_short, result_line, accent) — align colors with fig1
ROWS = [
    (
        "例1",
        "补索引",
        "EX1：stale → re-ingest → 复原 5 件 · L2 PASS",
        (70, 210, 255),
    ),
    (
        "例2",
        "拒答阈",
        "EX2：rag 阈 + 离题拒答 · qa 7/7 PASS",
        (165, 130, 255),
    ),
    (
        "例3",
        "守 SQL",
        "EX3：材料费 route sql · fan 6/6 PASS",
        (90, 235, 165),
    ),
    (
        "例4",
        "改配置",
        "EX4：润色开关演示 · eval-all 13/13 PASS",
        (255, 190, 95),
    ),
    (
        "例5",
        "权重探针",
        "EX5 A/B：有 doc 有引用 → 删 doc 基座无 ZT-（C 见 027）",
        (255, 115, 95),
    ),
]

LANE_W = 108
ROW_H = 96
PASS_GREEN = (100, 255, 170)


def _row_height(d: ImageDraw.ImageDraw, row: tuple, result_w: int) -> int:
    _, _, result, _ = row
    im = Image.new("RGB", (result_w, 200), (0, 0, 0))
    td = ImageDraw.Draw(im)
    end = draw_wrapped(td, 0, 0, result, result_w - 8, font(FS_BODY), TEXT_BODY)
    return max(ROW_H, end + 28)


def main() -> int:
    cw_probe = content_width(PAD + 28)
    result_w = cw_probe - LANE_W - 36
    scratch = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    row_heights = [_row_height(scratch, r, result_w) for r in ROWS]
    total = sum(row_heights) + len(ROWS) * 10
    h = PAD + 32 + 48 + 32 + total + 52 + PAD
    im, d, inner = new_figure(h)
    cw = content_width(inner)
    result_w = cw - LANE_W - 36
    y = PAD + 32

    d.text((inner, y), "本机五条路能跑通吗？", font=font(FS_TITLE, True), fill=TEXT_TITLE)
    y += 48
    d.text(
        (inner, y),
        "E:\\sovereign-ai-repo · deploy-verify-025-walkthrough · exit=0（2026-12-11）",
        font=font(FS_SUB),
        fill=TEXT_SUB,
    )
    y += 36

    for ri, row in enumerate(ROWS):
        badge, route, result, accent = row
        rh = row_heights[ri]
        d.rounded_rectangle((inner, y, inner + cw, y + rh), radius=16, fill=(14, 28, 48), outline=accent, width=3)

        lx = inner + 12
        d.rounded_rectangle((lx, y + 14, lx + LANE_W - 8, y + rh - 14), radius=12, fill=(18, 40, 68), outline=accent, width=2)
        d.text((lx + 14, y + 22), badge, font=font(FS_SMALL, True), fill=accent)
        d.text((lx + 8, y + 48), route, font=font(FS_SMALL, True), fill=TEXT_BODY)

        rx = inner + LANE_W + 20
        d.text((rx, y + 16), "本机验收", font=font(FS_SMALL, True), fill=TEXT_MUTED)
        draw_wrapped(d, rx, y + 40, result, result_w, font(FS_BODY), TEXT_BODY)
        d.text((inner + cw - 72, y + rh - 36), "PASS", font=font(FS_HEAD, True), fill=PASS_GREEN)

        y += rh + 10

    foot_y = y + 8
    d.rounded_rectangle((inner, foot_y, inner + cw, foot_y + 40), radius=10, fill=(22, 50, 42), outline=PASS_GREEN, width=2)
    d.text(
        (inner + 16, foot_y + 10),
        "收尾 · deploy-verify-p1-baseline · eval-all 13/13 · P1 baseline PASSED",
        font=font(FS_SMALL, True),
        fill=PASS_GREEN,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())