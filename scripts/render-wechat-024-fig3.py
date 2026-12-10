"""Fig3 · 024 section 4 — QLoRA four rules + gate chain."""

from __future__ import annotations

from pathlib import Path

from wechat024_figure_util import PAD, W, font, new_figure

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
    rule_h = 78
    h = PAD + 22 + 38 + 28 + len(RULES) * (rule_h + 10) + 88 + PAD
    im, d, inner = new_figure(h)
    y = PAD + 22
    d.text((inner, y), "图3 · 本机 QLoRA 四条硬规矩", font=font(24, True), fill=(255, 255, 255))
    y += 42
    d.text((inner, y), "开训前自检；与是否已有一键训练脚本无关", font=font(14), fill=(180, 210, 245))
    y += 32

    rw = W - 2 * inner - 8
    for num, title, desc in RULES:
        d.rounded_rectangle((inner, y, inner + rw, y + rule_h), radius=12, fill=(18, 32, 52), outline=(56, 210, 235), width=2)
        d.ellipse((inner + 16, y + 22, inner + 50, y + 56), fill=(255, 158, 62))
        d.text((inner + 26, y + 28), num, font=font(16, True), fill=(30, 40, 55))
        d.text((inner + 62, y + 18), title, font=font(16, True), fill=(245, 248, 255))
        d.text((inner + 62, y + 44), desc, font=font(13), fill=(175, 195, 220))
        y += rule_h + 10

    y += 12
    d.text((inner, y), "门禁一键串（示范仓库）", font=font(14, True), fill=(180, 210, 245))
    y += 26
    gw = (rw - 3 * 24) // 4
    gx = inner
    for i, name in enumerate(GATES):
        d.rounded_rectangle((gx, y, gx + gw, y + 36), radius=8, fill=(22, 50, 78), outline=(120, 220, 255), width=2)
        bb = d.textbbox((0, 0), name, font=font(12, True))
        tw = bb[2] - bb[0]
        d.text((gx + (gw - tw) // 2, y + 10), name, font=font(12, True), fill=(200, 235, 255))
        if i < 3:
            d.line((gx + gw + 4, y + 18, gx + gw + 20, y + 18), fill=(200, 215, 235), width=2)
            d.polygon([(gx + gw + 18, y + 13), (gx + gw + 24, y + 18), (gx + gw + 18, y + 23)], fill=(255, 158, 62))
        gx += gw + 24

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())