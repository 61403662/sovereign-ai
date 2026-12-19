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


def card(d, x, y, w, h, accent, title, big=None, lines=(), num=None, big_size=52):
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
        cy = para(d, x + 22, cy, ln, F(20), GREY, w - 44, gap=6) + 2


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
    im, d = canvas(620)
    header(d, "同一个模型，两条路，两种结果", "单问答对 ZT-，接回应用却答不出——落差不在权重")
    card(d, 48, 198, 452, 300, CYAN, "无检索单问", big="2/2", num="01",
         lines=["--model-only，只发问题原文", "答案含 ZT- · 无引用", "证明：训练有效"])
    card(d, 580, 198, 452, 300, PURPLE, "走应用 ask", big="0/2", num="02",
         lines=["先检索、拼上下文再问模型", "答：上下文未包含相关信息", "证明：边界有效"])
    arrow(d, 508, 348, 572, 348, CYAN_D)
    footer(d, "模型没忘，是应用不采信——这不是故障，是设计", 522)
    im.save(OUT / "fig1.jpg", "JPEG", quality=93, optimize=True)


def fig2():
    im, d = canvas(700)
    header(d, "两种问法，走的是两条路", "同一个模型，路径和判分都不同")
    d.text((48, 194), "① 无检索单问 · 测权重召回", font=F(25, True), fill=CYAN)
    y1 = 238
    node(d, 48, y1, 260, 66, "问题原文", CYAN)
    node(d, 410, y1, 260, 66, "模型（无上下文）", CYAN)
    node(d, 772, y1, 260, 66, "答案含 ZT-", CYAN)
    arrow(d, 312, y1 + 33, 404, y1 + 33, CYAN_D)
    arrow(d, 674, y1 + 33, 766, y1 + 33, CYAN_D)
    d.text((48, 342), "② 走应用 ask · 测口径认不认", font=F(25, True), fill=PURPLE)
    y2 = 386
    node(d, 48, y2, 200, 66, "问题", PURPLE)
    node(d, 292, y2, 200, 66, "检索", PURPLE)
    node(d, 536, y2, 200, 66, "拼上下文", PURPLE)
    node(d, 780, y2, 252, 66, "照上下文作答", PURPLE)
    arrow(d, 252, y2 + 33, 286, y2 + 33, CYAN_D)
    arrow(d, 496, y2 + 33, 530, y2 + 33, CYAN_D)
    arrow(d, 740, y2 + 33, 774, y2 + 33, CYAN_D)
    footer(d, "阶段 C 只测权重；应用只认上下文。判法不同，并不矛盾", 600)
    im.save(OUT / "fig2.jpg", "JPEG", quality=93, optimize=True)


def fig3():
    im, d = canvas(660)
    header(d, "应用开口前，先过两道关口", "提示词 + 拒答门禁，都在模型回答之前")
    card(d, 48, 198, 984, 160, CYAN, "关口 1 · 系统提示词", num="01",
         lines=["只按检索上下文作答；上下文不足就说「未包含相关信息」，不要编造。"])
    card(d, 48, 378, 984, 160, PURPLE, "关口 2 · 拒答门禁", num="02",
         lines=["最相关段落距离超过阈值，直接返回「上下文未包含相关信息。」，模型都不调用。"])
    footer(d, "探针 md 已下架、索引里没有 ZT-，两道题都过不了关", 562)
    im.save(OUT / "fig3.jpg", "JPEG", quality=93, optimize=True)


def fig4():
    im, d = canvas(640)
    header(d, "想让应用也答出 ZT-，该改哪里", "不是怪模型，是回到源头")
    card(d, 48, 198, 452, 300, ORANGE, "绕路：让权重偷答", num="01",
         lines=["绕过拒答门禁，让模型直接吐 ZT-", "没有出处、下不了架、不可审计", "不该进生产口径"])
    card(d, 580, 198, 452, 300, GREEN, "正路：回到文档", num="02",
         lines=["把规矩写回可引用文档，重新 ingest", "检索命中 → 答出 ZT- 并给出出处", "答案可审计，才是可控"])
    arrow(d, 508, 348, 572, 348, CYAN_D)
    footer(d, "能训练、能验证、也能管住，才算把主权握在自己手里", 542)
    im.save(OUT / "fig4.jpg", "JPEG", quality=93, optimize=True)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    for p in sorted(OUT.glob("fig*.jpg")):
        print("Wrote", p)
