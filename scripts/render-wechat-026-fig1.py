"""Fig1 · 026 section 1 — ask path vs answer source (flowchart)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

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


def _text_fits_one_line(d: ImageDraw.ImageDraw, text: str, max_w: int, fnt: ImageFont.FreeTypeFont) -> bool:
    bb = d.textbbox((0, 0), text, font=fnt)
    return bb[2] - bb[0] <= max_w


def _box_content_height(
    d: ImageDraw.ImageDraw,
    w: int,
    title: str,
    sub: str | None,
    *,
    title_center: bool = False,
) -> int:
    pad_x = 12
    inner_w = w - 2 * pad_x
    f_title = font(T_BODY, True)
    y = 16
    if title_center and _text_fits_one_line(d, title, inner_w, f_title):
        bb = d.textbbox((0, 0), title, font=f_title)
        y += bb[3] - bb[1]
    else:
        y = draw_wrapped(d, pad_x, y, title, inner_w, f_title, TEXT_TITLE)
    if sub:
        y += 8
        y = draw_wrapped(d, pad_x, y, sub, inner_w, font(T_SMALL), TEXT_MUTED)
    return y + 14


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
    title_center: bool = False,
) -> int:
    """Draw box; return y + h."""
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=fill, outline=accent, width=3)
    pad_x = 12
    inner_w = w - 2 * pad_x
    f_title = font(T_BODY, True)
    ty = y + 16
    if title_center and _text_fits_one_line(d, title, inner_w, f_title):
        bb = d.textbbox((0, 0), title, font=f_title)
        tw = bb[2] - bb[0]
        d.text((x + (w - tw) // 2, ty), title, font=f_title, fill=TEXT_TITLE)
        if sub:
            ty += bb[3] - bb[1] + 8
            draw_wrapped(d, x + pad_x, ty, sub, inner_w, font(T_SMALL), TEXT_MUTED)
    else:
        ty = draw_wrapped(d, x + pad_x, ty, title, inner_w, f_title, TEXT_TITLE)
        if sub:
            ty += 8
            draw_wrapped(d, x + pad_x, ty, sub, inner_w, font(T_SMALL), TEXT_MUTED)
    return y + h


def _box_autosize(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    *,
    title: str,
    sub: str | None = None,
    accent: tuple[int, int, int],
    fill: tuple[int, int, int] = DEEP,
    title_center: bool = False,
    min_h: int = 0,
) -> int:
    probe = Image.new("RGB", (w, 600), (0, 0, 0))
    pd = ImageDraw.Draw(probe)
    h = max(min_h, _box_content_height(pd, w, title, sub, title_center=title_center))
    _box(
        d,
        x,
        y,
        w,
        h,
        title=title,
        sub=sub,
        accent=accent,
        fill=fill,
        title_center=title_center,
    )
    return y + h


def _arrow_down(d: ImageDraw.ImageDraw, cx: int, y0: int, y1: int, color: tuple[int, int, int]) -> None:
    if y1 <= y0 + 4:
        return
    d.line((cx, y0, cx, y1 - 10), fill=color, width=5)
    d.polygon([(cx - 9, y1 - 18), (cx + 9, y1 - 18), (cx, y1 - 4)], fill=color)


def _arrow_h(d: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int]) -> None:
    if x1 > x0:
        d.line((x0, y, x1 - 10, y), fill=color, width=4)
        d.polygon([(x1 - 18, y - 7), (x1 - 18, y + 7), (x1 - 4, y)], fill=color)
    else:
        d.line((x0, y, x1 + 10, y), fill=color, width=4)
        d.polygon([(x1 + 18, y - 7), (x1 + 18, y + 7), (x1 + 4, y)], fill=color)


def _badge_in_column(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    col_w: int,
    text: str,
    accent: tuple[int, int, int],
) -> int:
    """Badge fit to column width; wrap if needed."""
    pad_x, pad_y = 8, 7
    inner_w = col_w - 2 * pad_x
    fnt = font(T_SMALL, True)
    probe = Image.new("RGB", (col_w, 200), (0, 0, 0))
    pd = ImageDraw.Draw(probe)
    end_y = draw_wrapped(pd, pad_x, pad_y, text, inner_w, fnt, (0, 0, 0))
    bh = end_y + pad_y
    d.rounded_rectangle((x, y, x + col_w, y + bh), radius=8, fill=accent, outline=(255, 255, 255), width=1)
    draw_wrapped(d, x + pad_x, y + pad_y, text, inner_w, fnt, (22, 32, 48))
    return y + bh


def _outcome_card(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    line1: str,
    line2: str,
    *,
    accent: tuple[int, int, int],
    line1_fill: tuple[int, int, int],
    min_h: int | None = None,
) -> int:
    pad = 12
    inner_w = w - 2 * pad
    probe = Image.new("RGB", (w, 300), (0, 0, 0))
    pd = ImageDraw.Draw(probe)
    py = pad
    py = draw_wrapped(pd, pad, py, line1, inner_w, font(T_SMALL, True), line1_fill)
    py += 6
    py = draw_wrapped(pd, pad, py, line2, inner_w, font(T_SMALL), TEXT_BODY)
    ch = max(py + pad, min_h or 0)

    d.rounded_rectangle((x, y, x + w, y + ch), radius=12, fill=DEEP, outline=accent, width=3)
    cy = y + pad
    cy = draw_wrapped(d, x + pad, cy, line1, inner_w, font(T_SMALL, True), line1_fill)
    cy += 6
    draw_wrapped(d, x + pad, cy, line2, inner_w, font(T_SMALL), TEXT_BODY)
    return y + ch


def main() -> int:
    # --- layout measure (heights only) ---
    inner = PAD + INNER_PAD
    cw = content_width(inner)
    lx_sql = inner
    lx_main = inner + int(cw * 0.24)
    main_w = cw - int(cw * 0.24) - 6
    sql_w = int(cw * 0.22)

    gap = 12
    bw = (main_w - 2 * gap) // 3

    branches = [
        ("hits 为空", "向量库未 ingest", MUTED_BOX, (22, 32, 52)),
        ("距太远", "rag_max_distance\n拒答闸", WARN, DEEP),
        ("有上下文", "塞进 prompt", CYAN, DEEP),
    ]
    branch_hs = []
    for title, sub, _, fill in branches:
        p = Image.new("RGB", (bw, 400), (0, 0, 0))
        pd = ImageDraw.Draw(p)
        branch_hs.append(_box_content_height(pd, bw, title, sub.replace("\n", " ")))
    bh = max(branch_hs)

    p_main = Image.new("RGB", (main_w, 400), (0, 0, 0))
    pm = ImageDraw.Draw(p_main)
    route_h = _box_content_height(
        pm,
        main_w,
        "规则路由（几乎总有 route）",
        "BOM/价钱 → sql · 含？ → clarify/compound · 其余 → rag",
    )
    chroma_h = _box_content_height(
        pm,
        main_w,
        "Chroma 检索（top_k · rerank）",
        "索引有切块时，往往会捞出几段",
    )
    start_h = max(56, _box_content_height(pm, main_w, "用户问题", None, title_center=True))

    ps = Image.new("RGB", (sql_w, 400), (0, 0, 0))
    psd = ImageDraw.Draw(ps)
    sql1 = _box_content_height(psd, sql_w, "SQLite", "模板合计")
    sql2 = _box_content_height(psd, sql_w, "生成 / 润色", None, title_center=True)

    ow = (main_w - 32 - gap) // 2
    po = Image.new("RGB", (ow, 300), (0, 0, 0))
    pod = ImageDraw.Draw(po)
    c1 = _box_content_height(pod, ow, "route: rag + 有引用且对题", "设计意图：答据在 ingest 的 md")
    c2 = _box_content_height(pod, ow, "无引用 · 仍答已删专属规矩", "怀疑 adapter/权重记忆 → 探针对照")
    card_h = max(c1, c2)
    bb_title = pod.textbbox((0, 0), "生成之后 · 你怎么判来源（非程序自动）", font=font(T_BODY, True))
    out_h = 14 + (bb_title[3] - bb_title[1]) + 14 + card_h + 16

    pf = Image.new("RGB", (cw, 120), (0, 0, 0))
    pfd_foot = ImageDraw.Draw(pf)
    foot_h = (
        draw_wrapped(
            pfd_foot,
            14,
            16,
            "挂 adapter：多数只改 models.yaml 的 chat tag · 上表路径不变",
            cw - 28,
            font(T_SMALL),
            TEXT_MUTED,
        )
        - 16
        + 20
    )

    badge_probe_h = 52

    y = inner + 20
    y += 54 + 46 + 34
    y += start_h + 28
    y += route_h + 28
    y += chroma_h + 22
    y += bh + 12 + badge_probe_h + 24
    y += out_h + 18
    y += foot_h + 14 + 38
    total_h = y + PAD + 8

    im, d, inner = _new_canvas(total_h)
    cw = content_width(inner)
    lx_sql = inner
    lx_main = inner + int(cw * 0.24)
    main_w = cw - int(cw * 0.24) - 6
    cx_main = lx_main + main_w // 2
    sql_w = int(cw * 0.22)
    bw = (main_w - 2 * gap) // 3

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

    d.text((lx_sql, y), "BOM", font=font(T_SMALL, True), fill=SQL_ACCENT)
    d.text((lx_main, y), "默认文档路 · RAG", font=font(T_SMALL, True), fill=RAG_ACCENT)
    y += 34

    y_start_top = y
    y = _box_autosize(
        d,
        lx_main,
        y,
        main_w,
        title="用户问题",
        accent=CYAN,
        title_center=True,
        min_h=start_h,
    )
    _arrow_down(d, cx_main, y_start_top + start_h, y, CYAN)

    route_y = y
    y_main = _box_autosize(
        d,
        lx_main,
        y,
        main_w,
        title="规则路由（几乎总有 route）",
        sub="BOM/价钱 → sql · 含？ → clarify/compound · 其余 → rag",
        accent=ORANGE,
        min_h=route_h,
    )

    sql_y = route_y + 18
    _arrow_h(d, lx_main, lx_sql + sql_w, sql_y + 28, SQL_ACCENT)
    sy = sql_y
    sy = _box_autosize(d, lx_sql, sy, sql_w, title="SQLite", sub="模板合计", accent=SQL_ACCENT, min_h=sql1)
    _arrow_down(d, lx_sql + sql_w // 2, sy - 4, sy + 8, SQL_ACCENT)
    sy += 8
    sy = _box_autosize(
        d,
        lx_sql,
        sy,
        sql_w,
        title="生成 / 润色",
        accent=SQL_ACCENT,
        title_center=True,
        min_h=sql2,
    )
    sy += 10
    _badge_in_column(d, lx_sql, sy, sql_w, "来源≈私有库", SQL_ACCENT)

    y = y_main + 20
    _arrow_down(d, cx_main, y_main, y, RAG_ACCENT)

    y = _box_autosize(
        d,
        lx_main,
        y,
        main_w,
        title="Chroma 检索（top_k · rerank）",
        sub="索引有切块时，往往会捞出几段",
        accent=RAG_ACCENT,
        min_h=chroma_h,
    )
    y += 22

    by = y
    subs = ["向量库未 ingest", "rag_max_distance 拒答闸", "塞进 prompt"]
    titles = ["hits 为空", "距太远", "有上下文"]
    accents = [MUTED_BOX, WARN, CYAN]
    fills = [(22, 32, 52), DEEP, DEEP]
    xs = [lx_main, lx_main + bw + gap, lx_main + 2 * (bw + gap)]
    badge_texts = ["不调 chat · 报错", "不调 chat · 拒答句", "调 Ollama chat"]

    for i in range(3):
        _box(
            d,
            xs[i],
            by,
            bw,
            bh,
            title=titles[i],
            sub=subs[i],
            accent=accents[i],
            fill=fills[i],
        )

    fork_y = y - 16
    d.line((cx_main, fork_y, cx_main, by - 8), fill=RAG_ACCENT, width=4)
    mid_y = by - 8
    d.line((xs[0] + bw // 2, mid_y, xs[2] + bw // 2, mid_y), fill=RAG_ACCENT, width=4)
    for bx in (xs[0] + bw // 2, xs[1] + bw // 2, xs[2] + bw // 2):
        _arrow_down(d, bx, mid_y, by, RAG_ACCENT)

    badge_bottoms = []
    for i in range(3):
        badge_bottoms.append(_badge_in_column(d, xs[i], by + bh + 12, bw, badge_texts[i], accents[i]))

    y = max(badge_bottoms) + 22

    panel_top = y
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
    oy = y + 14 + (bb_title[3] - bb_title[1]) + 14
    ox0 = lx_main + 16
    ox1 = ox0 + ow + gap
    _outcome_card(
        d,
        ox0,
        oy,
        ow,
        "route: rag + 有引用且对题",
        "设计意图：答据在 ingest 的 md",
        accent=GREEN,
        line1_fill=GREEN,
        min_h=card_h,
    )
    _outcome_card(
        d,
        ox1,
        oy,
        ow,
        "无引用 · 仍答已删专属规矩",
        "怀疑 adapter/权重记忆 → 探针对照",
        accent=WEIGHT,
        line1_fill=WEIGHT,
        min_h=card_h,
    )

    llm_cx = xs[2] + bw // 2
    d.line((llm_cx, badge_bottoms[2] + 6, llm_cx, panel_top - 6), fill=CYAN, width=3)
    d.line((llm_cx, panel_top - 6, cx_main, panel_top - 6), fill=CYAN, width=3)
    _arrow_down(d, cx_main, panel_top - 6, panel_top + 4, CYAN)

    y += out_h + 18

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
    crop_h = content_bottom + PAD + 4
    if crop_h < im.size[1]:
        im = im.crop((0, 0, W, crop_h))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())