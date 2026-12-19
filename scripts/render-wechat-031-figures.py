"""Render WeChat 031 figures — deep-navy card infographics matching article 030."""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "wechat-ready-031"
OUT.mkdir(parents=True, exist_ok=True)

W = 1080
BG_TOP = (12, 22, 46)
BG_BOT = (7, 12, 28)
GRID = (16, 30, 58)
CYAN = (77, 208, 225)
CYAN_D = (52, 128, 158)
PURPLE = (167, 139, 250)
ORANGE = (251, 191, 36)
GREEN = (74, 222, 128)
WHITE = (255, 255, 255)
GREY = (170, 188, 214)
CARD = (19, 29, 55)
RULE = (42, 72, 112)


def F(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    win = os.environ.get("WINDIR", r"C:\Windows")
    for base in (Path(win) / "Fonts", Path("/mnt/c/Windows/Fonts")):
        p = base / name
        if p.is_file():
            return ImageFont.truetype(str(p), size, index=0)
    raise SystemExit("font not found")


def canvas(h: int):
    im = Image.new("RGB", (W, h), BG_BOT)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(BG_TOP[i] * (1 - t) + BG_BOT[i] * t) for i in range(3))
        d.line((0, y, W, y), fill=c)
    for x in range(0, W, 54):
        d.line((x, 0, x, h), fill=GRID, width=1)
    for y in range(0, h, 54):
        d.line((0, y, W, y), fill=GRID, width=1)
    return im, d


def header(d, title, sub):
    d.rounded_rectangle((48, 44, 112, 50), radius=3, fill=CYAN)
    d.text((48, 64), title, font=F(42, True), fill=WHITE)
    d.text((50, 126), sub, font=F(22), fill=GREY)
    d.line((48, 170, W - 48, 170), fill=RULE, width=2)


def wrap(d, text, fnt, max_w):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=fnt) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, fnt, fill, max_w, gap=6):
    for ln in wrap(d, text, fnt, max_w):
        d.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + gap
    return y


def card(d, x, y, w, h, accent, title, big=None, lines=(), num=None, big_size=52, line_size=20):
    d.rounded_rectangle((x, y, x + w, y + h), radius=16, fill=CARD, outline=accent, width=2)
    d.rounded_rectangle((x + 20, y + 2, x + 92, y + 6), radius=2, fill=accent)
    cy = y + 24
    if num:
        d.rounded_rectangle((x + 20, cy, x + 64, cy + 30), radius=6, outline=accent, width=2)
        d.text((x + 32, cy + 3), num, font=F(18, True), fill=accent)
        cy += 44
    d.text((x + 22, cy), title, font=F(26, True), fill=WHITE)
    cy += 26 + 12
    if big:
        d.text((x + 22, cy), big, font=F(big_size, True), fill=accent)
        cy += big_size + 14
    for ln in lines:
        cy = para(d, x + 22, cy, ln, F(line_size), GREY, w - 44, gap=6) + 2


def arrow(d, x1, y1, x2, y2, color=CYAN):
    d.line((x1, y1, x2, y2), fill=color, width=3)
    a = math.atan2(y2 - y1, x2 - x1)
    for off in (2.6, -2.6):
        d.line(
            (x2, y2, x2 + 14 * math.cos(a + off), y2 + 14 * math.sin(a + off)),
            fill=color,
            width=3,
        )


def node(d, x, y, w, h, label, accent, fsize=22):
    d.rounded_rectangle((x, y, x + w, y + h), radius=12, fill=CARD, outline=accent, width=2)
    f = F(fsize, True)
    tw = d.textlength(label, font=f)
    d.text((x + (w - tw) / 2, y + (h - f.size) / 2 - 4), label, font=f, fill=WHITE)


def footer(d, text, y, h=64):
    d.rounded_rectangle((48, y, W - 48, y + h), radius=14, fill=(14, 30, 56), outline=CYAN_D, width=2)
    f = F(24, True)
    tw = d.textlength(text, font=f)
    d.text(((W - tw) / 2, y + (h - f.size) / 2 - 4), text, font=f, fill=WHITE)


def fig1():
    im, d = canvas(640)
    header(d, "三个结果，要分开讲", "误跑 RAG 0/2 是事故；无检索探针 2/2、应用回归 13/13 才是正解")
    cw, gap = 314, 20
    xs = [48, 48 + cw + gap, 48 + 2 * (cw + gap)]
    card(d, xs[0], 198, cw, 300, ORANGE, "误跑进普通 RAG", big="0/2", num="01", big_size=46,
         lines=["权重探针误跑进带检索的应用", "第一题缺 ZT- / 第二题带引用", "评测事故，不是成果"])
    card(d, xs[1], 198, cw, 300, CYAN, "无检索权重探针", big="2/2", num="02", big_size=46,
         lines=["--model-only 直发模型", "两题都过，含 ZT- 无引用", "证明训练有效"])
    card(d, xs[2], 198, cw, 300, GREEN, "原应用回归", big="13/13", num="03", big_size=40,
         lines=["RAG 7/7 + SQL 6/6", "另跑一次，仍然通过", "应用没被带坏"])
    footer(d, "模型没有忘；最初是评测走错了路径", 542)
    im.save(OUT / "fig1.jpg", "JPEG", quality=93, optimize=True)


def fig2():
    im, d = canvas(700)
    header(d, "两种问法，走的是两条路", "同一个模型，路径和判分都不同；误跑就发生在走错路")
    d.text((48, 194), "① 无检索单问 · 测权重召回", font=F(25, True), fill=CYAN)
    y1 = 238
    node(d, 48, y1, 260, 66, "问题原文", CYAN)
    node(d, 410, y1, 260, 66, "模型（无上下文）", CYAN)
    node(d, 772, y1, 260, 66, "答案含 ZT-", CYAN)
    arrow(d, 312, y1 + 33, 404, y1 + 33, CYAN_D)
    arrow(d, 674, y1 + 33, 766, y1 + 33, CYAN_D)
    d.text((48, 342), "② 普通 RAG · 测上下文口径", font=F(25, True), fill=PURPLE)
    y2 = 386
    node(d, 48, y2, 200, 66, "问题", PURPLE)
    node(d, 292, y2, 200, 66, "检索", PURPLE)
    node(d, 536, y2, 200, 66, "拼上下文", PURPLE)
    node(d, 780, y2, 252, 66, "照上下文作答", PURPLE)
    arrow(d, 252, y2 + 33, 286, y2 + 33, CYAN_D)
    arrow(d, 496, y2 + 33, 530, y2 + 33, CYAN_D)
    arrow(d, 740, y2 + 33, 774, y2 + 33, CYAN_D)
    footer(d, "阶段 C 只测权重；普通 RAG 只认上下文。用错路径，就会得到错结果", 600)
    im.save(OUT / "fig2.jpg", "JPEG", quality=93, optimize=True)


def fig3():
    im, d = canvas(660)
    header(d, "0/2 的两个 0，原因不一样", "两题判分不同；拒答门禁本次未开启，不是这次的成因")
    cw, gap = 314, 20
    xs = [48, 48 + cw + gap, 48 + 2 * (cw + gap)]
    card(d, xs[0], 198, cw, 300, CYAN, "第一题 · 主动说出 ZT-", num="01", line_size=18,
         lines=["判：答案含 ZT-，且无引用", "探针 md 已删、索引无 ZT-", "普通 RAG 命中别的文档", "→ 答案缺 ZT-"])
    card(d, xs[1], 198, cw, 300, PURPLE, "第二题 · 题面已带 ZT-", num="02", line_size=18,
         lines=["判：答出「不得/不能入库」", "且无引用", "普通 RAG 带回「外观检查」", "引用 → 判不过"])
    card(d, xs[2], 198, cw, 300, ORANGE, "拒答门禁 · 本次未开", num="03", line_size=18,
         lines=["日志 rag_reject_enabled:", "false（未开启）", "rag_max_distance 默认 null", "不能解释这次 0/2"])
    footer(d, "一个缺 ZT-，一个带引用；把 0/2 说成「模型忘了」是压成一回事", 542)
    im.save(OUT / "fig3.jpg", "JPEG", quality=93, optimize=True)


def fig4():
    im, d = canvas(680)
    header(d, "核心结论：模型没有忘", "最初是评测走错了路径")
    card(d, 48, 198, 452, 270, CYAN, "换回无检索权重探针", big="2/2", num="01",
         lines=["两题都通过，含 ZT- 无引用", "证明训练有效"])
    card(d, 580, 198, 452, 270, GREEN, "原应用回归另跑", big="13/13", num="02",
         lines=["RAG 7/7 + SQL 6/6", "应用仍然通过，没被带坏"])
    arrow(d, 508, 330, 572, 330, CYAN_D)
    d.rounded_rectangle((48, 486, W - 48, 554), radius=14, fill=(48, 30, 20), outline=ORANGE, width=2)
    d.text((70, 502), "把 0/2 写成「边界验证通过」，是把事故美化成业绩", font=F(24, True), fill=ORANGE)
    footer(d, "结果要能复现，路径要能说清，事故要能认出来", 582)
    im.save(OUT / "fig4.jpg", "JPEG", quality=93, optimize=True)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    for p in sorted(OUT.glob("fig*.jpg")):
        print("Wrote", p)
