"""Text zones for 024 cover (1200×512) — matches layout map."""

from __future__ import annotations

from dataclasses import dataclass

W, H = 1200, 512

TITLE_MAIN = "主权"
TITLE_ACCENT = "关于调整"
SUB = "先索引与配置 · 最后才动权重"
ROW = ("规矩 · 索引", "数字 · SQL", "口吻 · LoRA")
ROW_SUB = ("ingest", "只信库", "轻→重")
TAG = "概念篇"
BRAND = "主权 AI 专题"

FS_TITLE = 62
FS_SUB = 30
FS_ROW = 26
FS_ROW_SUB = 22
FS_TAG = 26
FS_BRAND = 26


@dataclass(frozen=True)
class Zone:
    id: str
    label: str
    box: tuple[int, int, int, int]  # x1,y1,x2,y2 guide


# 版式地图（与 render-wechat-024-cover.py 一致）
ZONES = (
    Zone("brand", "系列 · 主权 AI 专题", (36, 28, 340, 72)),
    Zone("tag", "概念篇", (W - 200, 28, W - 36, 76)),
    Zone("center", "画面 · 机房通道 + 全息像（无字）", (360, 60, W - 360, H - 200)),
    Zone("sub", "副标", (36, H - 128, 560, H - 72)),
    Zone("title", "主标题 · 主权 / 关于调整", (W - 520, H - 132, W - 36, H - 36)),
    Zone("chips", "三列要点", (120, H - 198, W - 120, H - 140)),
)