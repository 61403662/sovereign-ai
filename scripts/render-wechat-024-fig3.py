"""Fig3 · 024 section 4 — QLoRA rules (large type)."""

from __future__ import annotations

from pathlib import Path

from wechat024_figure_util import (
    CYAN,
    FS_BODY,
    FS_SMALL,
    FS_SUB,
    FS_TITLE,
    ORANGE,
    PAD,
    TEXT_BODY,
    TEXT_SUB,
    TEXT_TITLE,
    content_width,
    draw_wrapped,
    font,
    new_figure,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-024-fig3.jpg"

RULES = [
    ("1", "版本可指认", "基座 tag · adapter 目录 · 语料 hash；勿用 latest"),
    ("2", "数据边界", "训练语料脱敏；密文不进 Git"),
    ("3", "价钱仍只信 SQL", "训后 eval-all；编数字即作废 adapter"),
    ("4", "门禁顺序不变", "preflight → health → ingest → eval-all"),
]
GATES = ["preflight", "health", "ingest", "eval-all"]


def main() -> int:
    rule_h = 108
    h = PAD + 28 + 52 + 36 + len(RULES) * (rule_h + 14) + 100 + PAD
    im, d, inner = new_figure(h)
    cw = content_width(inner)
    y = PAD + 28
    d.text((inner, y), "图3 · 本机 QLoRA 四条硬规矩", font=font(FS_TITLE, True), fill=TEXT_TITLE)
    y += 52
    d.text((inner, y), "开训前自检", font=font(FS_SUB), fill=TEXT_SUB)
    y += 40

    for num, title, desc in RULES:
        d.rounded_rectangle((inner, y, inner + cw, y + rule_h), radius=14, fill=(14, 28, 48), outline=CYAN, width=3)
        d.ellipse((inner + 20, y + 30, inner + 58, y + 68), fill=ORANGE)
        d.text((inner + 32, y + 38), num, font=font(FS_BODY, True), fill=(25, 38, 55))
        d.text((inner + 72, y + 22), title, font=font(FS_BODY, True), fill=TEXT_TITLE)
        draw_wrapped(d, inner + 72, y + 54, desc, cw - 88, font(FS_BODY), TEXT_BODY)
        y += rule_h + 14

    y += 8
    d.text((inner, y), "门禁一键串", font=font(FS_SMALL, True), fill=TEXT_SUB)
    y += 34
    gw = (cw - 3 * 28) // 4
    gx = inner
    for i, name in enumerate(GATES):
        d.rounded_rectangle((gx, y, gx + gw, y + 44), radius=10, fill=(18, 48, 78), outline=CYAN, width=2)
        bb = d.textbbox((0, 0), name, font=font(FS_SMALL, True))
        tw = bb[2] - bb[0]
        d.text((gx + (gw - tw) // 2, y + 12), name, font=font(FS_SMALL, True), fill=TEXT_BODY)
        if i < 3:
            d.line((gx + gw + 6, y + 22, gx + gw + 26, y + 22), fill=(220, 230, 245), width=3)
            d.polygon([(gx + gw + 22, y + 16), (gx + gw + 30, y + 22), (gx + gw + 22, y + 28)], fill=ORANGE)
        gx += gw + 28

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=95, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())