"""Fig1 · 026 section 1 — ask path vs answer source (flowchart)."""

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
    W,
    content_width,
    draw_wrapped,
    font,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-026-fig1.jpg"

# 026 正文图：比 024 util 默认再大一号，手机缩放后仍可读
T_TITLE = 42
T_SUB = 28
T_BODY = 26
T_SMALL = 23
T_CAP = 20

PANEL = (22, 38, 62)
PANEL_EDGE = (90, 180, 230)
INNER_PAD = 28

GREEN = (90, 235, 165)
SQL_ACCENT = (70, 210, 255)
RAG_ACCENT = (165, 130, 255)
WARN = (255, 200, 90)
WEIGHT = (255, 115, 95)
MUTED_BOX = (45, 58, 82)
DEEP = (14, 28, 48)


def _new_canvas(height: int) -> tuple[Image.Image, ImageDraw.ImageDraw, int]:
    im = Image.new("RGB", (W, height), (240, 244, 250))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(
        (PAD, PAD, W - PAD, height - PAD),
        radius=24,
        fill=PANEL,
        outline=PANEL_EDGE,
        width=4,
    )
    return im, d, PAD + INNER_PAD


def _center_text(d: ImageDraw.ImageDraw, x0: int, x1: int, y: int, text: str, fnt, fill) -> int:
    bb = d.textbbox((0, 0), text, font=fnt)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    cx = x0 + (x1 - x0 - tw) // 2
    d.text((cx, y), text, font=fnt, fill=fill)
    return y + th


def _box(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    title: str,
    sub: str | None = None,
    accent: tuple[int, int, int],
    fill: tuple[int, int, int] = DEEP,
) -> None:
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=fill, outline=accent, width=3)
    ty = y + 16
    ty = _center_text(d, x, x + w, ty, title, font(T_BODY, True), TEXT_TITLE)
    if sub:
        ty += 8
        draw_wrapped(d, x + 12, ty, sub, w - 24, font(T_SMALL), TEXT_MUTED)


def _arrow_down(d: ImageDraw.ImageDraw, cx: int, y0: int, y1: int, color: tuple[int, int, int]) -> None:
    d.line((cx, y0, cx, y1 - 10), fill=color, width=5)
    d.polygon([(cx - 9, y1 - 18), (cx + 9, y1 - 18), (cx, y1 - 4)], fill=color)


def _arrow_h(d: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int]) -> None:
    if x1 > x0:
        d.line((x0, y, x1 - 10, y), fill=color, width=4)
        d.polygon([(x1 - 18, y - 7), (x1 - 18, y + 7), (x1 - 4, y)], fill=color)
    else:
        d.line((x0, y, x1 + 10, y), fill=color, width=4)
        d.polygon([(x1 + 18, y - 7), (x1 + 18, y + 7), (x1 + 4, y)], fill=color)


def _badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, accent: tuple[int, int, int]) -> int:
    fnt = font(T_SMALL, True)
    bb = d.textbbox((0, 0), text, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 12, 8
    h = th + pad_y * 2
    d.rounded_rectangle(
        (x, y, x + tw + pad_x * 2, y + h),
        radius=8,
        fill=accent,
        outline=(255, 255, 255),
        width=1,
    )
    d.text((x + pad_x, y + pad_y), text, font=fnt, fill=(22, 32, 48))
    return y + h


def _estimate_height() -> int:
    """Single source of truth for canvas height (no bottom留白)."""
    inner = PAD + INNER_PAD
    y = inner + 20
    y += 54 + 46 + 34  # title, sub, lane
    y += 68 + 28  # start + arrow
    y += 92 + 28  # route + arrow
    y += 78 + 22  # chroma + fork
    y += 132 + 12 + 40 + 36  # branch boxes + badge + gap
    y += 156 + 18  # outcomes
    y += 62 + 14 + 38  # footer + legend
    return y + PAD + 8


def main() -> int:
    h = _estimate_height()
    im, d, inner = _new_canvas(h)
    cw = content_width(inner)
    y = inner + 20

    d.text((inner, y), "ask 怎么走 · 来源怎么判", font=font(T_TITLE, True), fill=TEXT_TITLE)
    y += 54
    d.text(
        (inner, y),
        "程序路径（route）可观测 · 答案来源要对账：库 / 索引 / 权重",
        font=font(T_SUB),
        fill=TEXT_SUB,
    )
    y += 46

    lx_sql = inner
    lx_main = inner + int(cw * 0.22)
    main_w = cw - int(cw * 0.22) - 8
    cx_main = lx_main + main_w // 2

    d.text((lx_sql, y), "BOM", font=font(T_SMALL, True), fill=SQL_ACCENT)
    d.text((lx_main, y), "默认文档路 · RAG", font=font(T_SMALL, True), fill=RAG_ACCENT)
    y += 34

    start_h = 68
    _box(d, lx_main, y, main_w, start_h, title="用户问题", accent=CYAN)
    _arrow_down(d, cx_main, y + start_h, y + start_h + 28, CYAN)
    y += start_h + 28

    route_h = 92
    route_y = y
    _box(
        d,
        lx_main,
        y,
        main_w,
        route_h,
        title="规则路由（几乎总有 route）",
        sub="BOM/价钱 → sql · 含？ → clarify/compound · 其余 → rag",
        accent=ORANGE,
    )

    sql_w = int(cw * 0.20)
    sql_y = route_y + 22
    _arrow_h(d, lx_main, lx_sql + sql_w, sql_y + 34, SQL_ACCENT)
    _box(d, lx_sql, sql_y, sql_w, 92, title="SQLite", sub="模板合计", accent=SQL_ACCENT)
    _arrow_down(d, lx_sql + sql_w // 2, sql_y + 92, sql_y + 118, SQL_ACCENT)
    _box(d, lx_sql, sql_y + 118, sql_w, 60, title="生成 / 润色", accent=SQL_ACCENT)
    _badge(d, lx_sql, sql_y + 188, "来源≈私有库", SQL_ACCENT)

    y += route_h + 28
    _arrow_down(d, cx_main, y - 28, y, RAG_ACCENT)

    chroma_h = 78
    _box(
        d,
        lx_main,
        y,
        main_w,
        chroma_h,
        title="Chroma 检索（top_k · rerank）",
        sub="索引有任意切块时，往往会捞出几段",
        accent=RAG_ACCENT,
    )
    y += chroma_h + 22

    gap = 12
    bw = (main_w - 2 * gap) // 3
    by = y
    bh = 132

    x0 = lx_main
    _box(
        d,
        x0,
        by,
        bw,
        bh,
        title="hits 为空",
        sub="向量库未 ingest",
        accent=MUTED_BOX,
        fill=(22, 32, 52),
    )
    b0 = _badge(d, x0 + 6, by + bh + 12, "不调 chat · 报错", MUTED_BOX)

    x1 = lx_main + bw + gap
    _box(
        d,
        x1,
        by,
        bw,
        bh,
        title="距太远",
        sub="rag_max_distance 拒答闸",
        accent=WARN,
    )
    _badge(d, x1 + 6, by + bh + 12, "不调 chat · 拒答句", WARN)

    x2 = lx_main + 2 * (bw + gap)
    _box(d, x2, by, bw, bh, title="有上下文", sub="塞进 prompt", accent=CYAN)
    _badge(d, x2 + 6, by + bh + 12, "调 Ollama chat", CYAN)

    fork_y = y - 16
    d.line((cx_main, fork_y, cx_main, by - 8), fill=RAG_ACCENT, width=4)
    mid_y = by - 8
    d.line((x0 + bw // 2, mid_y, x2 + bw // 2, mid_y), fill=RAG_ACCENT, width=4)
    for bx in (x0 + bw // 2, x1 + bw // 2, x2 + bw // 2):
        _arrow_down(d, bx, mid_y, by, RAG_ACCENT)

    y = max(b0, by + bh + 12 + 40) + 24

    out_h = 156
    d.rounded_rectangle(
        (lx_main, y, lx_main + main_w, y + out_h),
        radius=16,
        fill=(12, 24, 42),
        outline=CYAN,
        width=2,
    )
    d.text(
        (lx_main + 16, y + 14),
        "生成之后 · 你怎么判来源（非程序自动）",
        font=font(T_BODY, True),
        fill=TEXT_SUB,
    )

    ow = (main_w - 32 - gap) // 2
    oy = y + 50
    ox0 = lx_main + 16
    ox1 = ox0 + ow + gap
    card_h = 82

    d.rounded_rectangle((ox0, oy, ox0 + ow, oy + card_h), radius=12, fill=DEEP, outline=GREEN, width=3)
    draw_wrapped(
        d,
        ox0 + 12,
        oy + 12,
        "route: rag + 有引用且对题",
        ow - 24,
        font(T_SMALL, True),
        GREEN,
    )
    draw_wrapped(
        d,
        ox0 + 12,
        oy + 40,
        "设计意图：答据在 ingest 的 md",
        ow - 24,
        font(T_SMALL),
        TEXT_BODY,
    )

    d.rounded_rectangle((ox1, oy, ox1 + ow, oy + card_h), radius=12, fill=DEEP, outline=WEIGHT, width=3)
    draw_wrapped(
        d,
        ox1 + 12,
        oy + 12,
        "无引用 · 仍答已删专属规矩",
        ow - 24,
        font(T_SMALL, True),
        WEIGHT,
    )
    draw_wrapped(
        d,
        ox1 + 12,
        oy + 40,
        "怀疑 adapter/权重记忆 → 探针对照",
        ow - 24,
        font(T_SMALL),
        TEXT_BODY,
    )

    llm_cx = x2 + bw // 2
    d.line((llm_cx, by + bh + 12 + 38, llm_cx, y - 6), fill=CYAN, width=3)
    d.line((llm_cx, y - 6, cx_main, y - 6), fill=CYAN, width=3)
    _arrow_down(d, cx_main, y - 6, y + 4, CYAN)

    y += out_h + 18

    foot_h = 62
    d.rounded_rectangle(
        (inner, y, inner + cw, y + foot_h),
        radius=12,
        fill=(18, 38, 62),
        outline=PANEL_EDGE,
        width=2,
    )
    draw_wrapped(
        d,
        inner + 14,
        y + 16,
        "挂 adapter：多数只改 models.yaml 的 chat tag · 上表路径不变",
        cw - 28,
        font(T_SMALL),
        TEXT_MUTED,
    )

    ly = y + foot_h + 14
    d.text((inner, ly), "图例", font=font(T_CAP, True), fill=TEXT_SUB)
    items = [
        (SQL_ACCENT, "库"),
        (GREEN, "索引"),
        (WEIGHT, "权重"),
        (WARN, "拒答闸"),
        (MUTED_BOX, "终止"),
    ]
    lx = inner + 52
    for ac, lab in items:
        d.rounded_rectangle((lx, ly + 2, lx + 20, ly + 22), radius=4, fill=ac)
        d.text((lx + 28, ly), lab, font=font(T_CAP), fill=TEXT_BODY)
        lx += 92

    content_bottom = ly + 36
    if content_bottom + PAD < h - 4:
        crop_h = content_bottom + PAD + 4
        im = im.crop((0, 0, W, crop_h))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())