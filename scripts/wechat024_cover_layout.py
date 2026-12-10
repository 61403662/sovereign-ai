"""Text zones for 024 cover — title top-left, series tag bottom-left."""

from __future__ import annotations

from dataclasses import dataclass

W, H = 1200, 512

TITLE_LINE1 = "主权 AI"
TITLE_LINE2 = "关于调整"
SERIES_TAG = "主权AI - 专题篇"  # 右下

FS_TITLE1 = 56
FS_TITLE2 = 62  # 副题略大，手机端更易读
FS_SERIES = 28

@dataclass(frozen=True)
class Zone:
    id: str
    label: str
    box: tuple[int, int, int, int]


ZONES = (
    Zone("title", "主标题（左上）", (32, 24, 520, 150)),
    Zone("series", "专题标注（右下）", (W - 420, H - 72, W - 32, H - 24)),
    Zone("scene", "画面区（无字）", (200, 40, W - 40, H - 90)),
)