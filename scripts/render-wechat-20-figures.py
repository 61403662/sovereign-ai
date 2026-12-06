"""Render AI-20 cover + fig1 (health CLI/HTTP) + fig2 (field groups) + fig3 (flow)."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

W = 1080
BG = (26, 29, 35)
PANEL = (32, 36, 44)
TITLE_BAR = (45, 50, 60)
GREEN = (110, 220, 150)
CYAN = (120, 200, 255)
YELLOW = (230, 200, 120)
MUTED = (140, 148, 160)
WHITE = (230, 232, 236)
ACCENT = (80, 180, 120)
BLUE_BOX = (38, 55, 78)
ARROW = (100, 160, 220)


def _fonts() -> tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
    candidates = [
        ROOT / "assets" / "fonts" / "NotoSansSC-Regular.otf",
        "/mnt/c/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
    ]
    candidates = [str(p) for p in candidates]
    path = next((p for p in candidates if Path(p).is_file()), None)
    if not path:
        raise SystemExit("No CJK font found; install fonts-noto-cjk")
    return (
        ImageFont.truetype(path, 26, index=0),
        ImageFont.truetype(path, 20, index=0),
        ImageFont.truetype(path, 17, index=0),
    )


def _traffic(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x + i * 22, y, x + i * 22 + 14, y + 14), fill=color)


def _save(path: Path, im: Image.Image) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=92, optimize=True)
    print(f"Wrote {path} ({im.size[0]}x{im.size[1]})")


def render_cover(ft, fs, fm) -> None:
    im = Image.new("RGB", (1200, 512), (18, 22, 28))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1200, 512), fill=(22, 28, 38))
    d.rounded_rectangle((48, 48, 1152, 464), radius=24, fill=(30, 38, 52))
    d.text((80, 100), "主权 AI · 系列", font=fs, fill=MUTED)
    d.text((80, 150), "AI-20  配置即边界", font=ft, fill=WHITE)
    d.text((80, 210), "health 看见什么", font=ft, fill=CYAN)
    d.text((80, 300), "/health  =  sovereign-health.cmd  ·  同一份 JSON", font=fm, fill=MUTED)
    d.rounded_rectangle((80, 360, 520, 420), radius=10, fill=(40, 70, 55))
    d.text((100, 372), "能力 C3 · docs/config/README.md", font=fm, fill=GREEN)
    _save(ASSETS / "sovereign-ai-20-cover-v1.jpg", im)


def render_fig1(ft, fs, fm) -> None:
    health = {
        "ok": True,
        "models_config_file": "config/models.yaml",
        "models_config_from_example": False,
        "rag_config_file": "config/rag.yaml",
        "chroma_persist_dir": "storage/chroma",
        "bom_db_path": r"E:\sovereign-ai-repo\storage\sqlite\fan_bom.db",
        "ollama_local_ok": True,
        "ollama_chat_model": "qwen2.5:7b-instruct-q4_K_M",
        "ingest_manifest": True,
        "ingest_manifest_files": 6,
        "ingest_manifest_chunks": 182,
        "rag_reject_enabled": False,
        "env_sovereign_ask_audit": False,
    }
    PAD = 36
    block = json.dumps(health, ensure_ascii=False, indent=2)
    lines = block.splitlines()
    h = PAD * 2 + 52 + len(lines) * 22 + 140
    im = Image.new("RGB", (W, h), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PAD, PAD, W - PAD, h - PAD), radius=12, fill=PANEL)
    _traffic(d, PAD + 16, PAD + 14)
    d.text((PAD + 90, PAD + 8), "Deploy · health 对账（节选）", font=fs, fill=WHITE)

    y = PAD + 52
    d.text((PAD + 20, y), r".\scripts\sovereign-health.cmd", font=fm, fill=YELLOW)
    y += 28
    for line in lines:
        col = WHITE
        if "models_config_from_example" in line:
            col = GREEN
        elif "ingest_manifest" in line and ":" in line:
            col = CYAN
        d.text((PAD + 24, y), line, font=fm, fill=col)
        y += 22

    y += 12
    d.line((PAD + 20, y, W - PAD - 20, y), fill=TITLE_BAR, width=2)
    y += 16
    d.text(
        (PAD + 20, y),
        "Invoke-RestMethod http://127.0.0.1:8787/health  →  与上表同键同值",
        font=fm,
        fill=MUTED,
    )
    y += 36
    d.rounded_rectangle((PAD + 20, y, PAD + 420, y + 36), radius=8, fill=(40, 70, 55))
    d.text((PAD + 32, y + 7), "ok · ollama_local_ok · manifest 已对齐", font=fm, fill=ACCENT)

    d.text((PAD + 20, h - PAD - 32), "主权 AI-20 · 配置即边界", font=fm, fill=MUTED)
    _save(ASSETS / "sovereign-ai-20-fig1.jpg", im)


def render_fig2(ft, fs, fm) -> None:
    groups = [
        ("配置从哪读", "models_config_* · rag_config_file\nchroma_persist_dir · chunk 参数", CYAN),
        ("数据边界", "bom_db_path · external\nbom_read_only", YELLOW),
        ("推理 Ollama", "base_url · chat/embed 模型\nollama_local_ok", GREEN),
        ("RAG · manifest", "ingest_manifest_*\nrag_max_distance_effective", ACCENT),
        ("运维开关", "ask_audit · sql_nl_format\nenv_sovereign_*", (200, 160, 255)),
    ]
    PAD = 40
    row_h = 118
    H = PAD * 2 + 70 + len(groups) * (row_h + 14)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((PAD, PAD), "health JSON · 五组速览", font=ft, fill=WHITE)
    d.text((PAD, PAD + 38), "扫一眼再改 config / env", font=fm, fill=MUTED)

    y = PAD + 78
    for title, body, color in groups:
        d.rounded_rectangle((PAD, y, W - PAD, y + row_h), radius=14, fill=PANEL)
        d.rounded_rectangle((PAD + 12, y + 12, PAD + 16, y + row_h - 12), radius=4, fill=color)
        d.text((PAD + 32, y + 16), title, font=fs, fill=color)
        ty = y + 52
        for line in body.split("\n"):
            d.text((PAD + 32, ty), line, font=fm, fill=WHITE)
            ty += 26
        y += row_h + 14

    d.text((PAD, H - PAD - 24), "完整列表 · docs/config/README.md", font=fm, fill=MUTED)
    _save(ASSETS / "sovereign-ai-20-fig2.jpg", im)


def render_fig3(ft, fs, fm) -> None:
    PAD = 40
    H = 520
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((PAD, PAD), "一份快照 · 两个入口", font=ft, fill=WHITE)

    boxes = [
        (PAD, 100, 300, 200, "config/\nmodels.yaml\nrag.yaml"),
        (PAD, 230, 300, 310, "SOVEREIGN_*\n环境变量"),
        (390, 140, 690, 270, "sovereign_ai.\nhealth_snapshot\n· collect_health_payload"),
        (780, 100, 1040, 200, "serve\nGET /health"),
        (780, 220, 1040, 320, "sovereign-health.cmd\n(CLI)"),
    ]
    for x1, y1, x2, y2, text in boxes:
        d.rounded_rectangle((x1, y1, x2, y2), radius=12, fill=BLUE_BOX)
        lines = text.split("\n")
        ty = y1 + (y2 - y1 - len(lines) * 22) // 2
        for line in lines:
            d.text((x1 + 16, ty), line, font=fm, fill=WHITE)
            ty += 22

    for start, end in [((300, 150), (390, 180)), ((300, 270), (390, 220)), ((690, 190), (780, 150)), ((690, 210), (780, 270))]:
        d.line(start + end, fill=ARROW, width=3)
        ex, ey = end
        d.polygon([(ex, ey), (ex - 12, ey - 6), (ex - 12, ey + 6)], fill=ARROW)

    d.text((PAD, 360), "serve.app 只调用 collect_health_payload()，避免 HTTP 与 CLI 漂移", font=fm, fill=MUTED)
    d.rounded_rectangle((PAD, 400, W - PAD, 470), radius=10, fill=(40, 55, 48))
    d.text((PAD + 16, 418), "改 config / env  →  preflight  →  health  →  ask / eval", font=fs, fill=GREEN)
    _save(ASSETS / "sovereign-ai-20-fig3.jpg", im)


def main() -> int:
    ft, fs, fm = _fonts()
    render_cover(ft, fs, fm)
    render_fig1(ft, fs, fm)
    render_fig2(ft, fs, fm)
    render_fig3(ft, fs, fm)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())