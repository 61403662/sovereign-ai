"""Render AI-18 fig1 (health + ask.jsonl) from Deploy-verified strings — PIL terminal style."""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "sovereign-ai-18-fig1.jpg"

W, PAD = 1080, 36
BG = (26, 29, 35)
PANEL = (32, 36, 44)
TITLE_BAR = (45, 50, 60)
GREEN = (110, 220, 150)
CYAN = (120, 200, 255)
YELLOW = (230, 200, 120)
MUTED = (140, 148, 160)
WHITE = (230, 232, 236)
ACCENT = (80, 180, 120)

HEALTH = {
    "ok": True,
    "ask_audit": True,
    "bom_db": True,
    "bom_db_path": r"E:\sovereign-ai-repo\storage\sqlite\fan_bom.db",
    "bom_db_external": False,
    "ollama_local_ok": True,
    "ingest_manifest": True,
    "ingest_manifest_files": 6,
    "rag_reject_enabled": False,
}

AUDIT_LINES = [
    {
        "ts": "2026-12-04T11:05:53.902113+00:00",
        "question": "做一台XF-120材料费多少钱？",
        "clarify_choice": None,
        "ok": True,
        "route": "sql",
        "routes": None,
        "intent": "estimate_cost",
        "error": None,
    },
    {
        "ts": "2026-12-04T11:06:22.922584+00:00",
        "question": "每批尺寸抽检至少几件？",
        "clarify_choice": None,
        "ok": True,
        "route": "rag",
        "routes": None,
        "intent": None,
        "error": None,
    },
]


def _fonts() -> tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
    candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
    ]
    path = next((p for p in candidates if Path(p).is_file()), None)
    if not path:
        raise SystemExit("No CJK font found; install fonts-noto-cjk or place Noto under assets/fonts/")
    return (
        ImageFont.truetype(path, 22, index=0),
        ImageFont.truetype(path, 18, index=0),
        ImageFont.truetype(path, 15, index=0),
    )


def _traffic_lights(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x + i * 22, y, x + i * 22 + 14, y + 14), fill=color)


def _json_block(obj, highlight_keys: set[str]) -> list[tuple[str, str]]:
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    lines: list[tuple[str, str]] = []
    for line in raw.splitlines():
        style = "plain"
        for key in highlight_keys:
            if f'"{key}"' in line:
                style = "highlight" if key == "ask_audit" else "key"
                break
        lines.append((line, style))
    return lines


def _draw_json(
    d: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    lines: list[tuple[str, str]],
    font: ImageFont.FreeTypeFont,
    max_w: int,
) -> int:
    x, y = xy
    for text, style in lines:
        color = WHITE
        if style == "highlight":
            color = GREEN
        elif style == "key":
            color = CYAN
        if ":" in text and '"' in text.split(":")[0]:
            # tint string values slightly
            if style == "plain" and text.strip().endswith(","):
                pass
        d.text((x, y), text, font=font, fill=color)
        y += 24
    return y


def main() -> int:
    font_title, font_mono, font_small = _fonts()
    health_lines = _json_block(HEALTH, {"ask_audit", "bom_db_path"})
    audit_text = "\n".join(
        json.dumps(row, ensure_ascii=False) for row in AUDIT_LINES
    )
    wrapped_audit = []
    for line in audit_text.splitlines():
        if len(line) > 92:
            wrapped_audit.extend(textwrap.wrap(line, width=92))
        else:
            wrapped_audit.append(line)

    h_health = 24 * len(health_lines) + 100
    h_audit = 24 * len(wrapped_audit) + 100
    H = PAD * 2 + 44 + h_health + 12 + h_audit + 50

    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # window chrome
    d.rounded_rectangle((PAD, PAD, W - PAD, H - PAD), radius=12, fill=PANEL)
    _traffic_lights(d, PAD + 16, PAD + 14)
    d.text((PAD + 90, PAD + 10), "ask-audit · Deploy E:\\sovereign-ai-repo", font=font_title, fill=WHITE)

    y = PAD + 52
    d.text((PAD + 20, y), "Invoke-RestMethod http://127.0.0.1:8787/health", font=font_small, fill=MUTED)
    y += 32
    y = _draw_json(d, (PAD + 24, y), health_lines, font_mono, W - PAD * 2)

    y += 16
    d.line((PAD + 20, y, W - PAD - 20, y), fill=TITLE_BAR, width=2)
    y += 20
    d.text(
        (PAD + 20, y),
        r"Get-Content .\storage\audit\ask.jsonl -Tail 2 -Encoding utf8",
        font=font_small,
        fill=MUTED,
    )
    y += 32
    for line in wrapped_audit:
        col = GREEN if '"route": "sql"' in line or '"route": "rag"' in line else WHITE
        if '"intent": "estimate_cost"' in line:
            col = CYAN
        d.text((PAD + 24, y), line, font=font_mono, fill=col)
        y += 24

    # badge
    badge = "无 answer 字段"
    bx, by = W - PAD - 200, H - PAD - 44
    d.rounded_rectangle((bx, by, W - PAD - 20, by + 32), radius=8, fill=(40, 70, 55))
    d.text((bx + 14, by + 5), badge, font=font_small, fill=ACCENT)

    d.text((PAD + 20, H - PAD - 36), "主权 AI-18 · 记路不记答", font=font_small, fill=MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=92, optimize=True)
    print(f"Wrote {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())