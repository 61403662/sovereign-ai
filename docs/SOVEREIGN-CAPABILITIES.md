# 主权 AI · 技术要点（实践清单）

**原则**（见 `docs/journal/SERIES-EDITORIAL.md`）：练 **本事**（数据/规矩谁说了算、本机可验），不逐个路由开公众号。

## 已实践（代码 + Deploy 可跟做）

| 要点 | 能力含义 | 主要落点 |
|------|----------|----------|
| 算数只信库 | BOM 不经云端估 | `bom/queries`, eval fan 6 题 |
| 规矩只信语料 | RAG + 引用 | ingest, ask citations |
| 一口径一问 | 单 `ask` | `runner.ask_question` |
| 本机可回归 | 行为可重复验收 | `eval-all`, route 字段 |
| 私有数据不进 Git | 数据主权边界 | `data/private`, gitignore |
| 私有 BOM 灌库 | 你得先导入 | `bom-import-private` |
| 外部 BOM 只读指读 | 数在盘上也只读 SQL | `SOVEREIGN_BOM_DB` |
| 双意图不瞎猜 | 人可选路 / 复合答 | clarify, compound（路由细节不单开系列） |
| SQL 只展示不篡改 | nl_format 不改 data | 08 |
| 语料与索引一致 | 删稿后向量不悬空 | `ingest --prune` |
| 本机问答留痕 | 路由可审计、不落答案正文 | `SOVEREIGN_ASK_AUDIT` → `storage/audit/ask.jsonl` |

## 尚未实践（按优先级排队）

| 优先级 | 要点 | 能力含义 | 状态 |
|--------|------|----------|------|
| P2 | **模型与推理边界** | 仅本机 Ollama；health 暴露模型与 base_url | 规划中 |
| P2 | **语料 ingest 清单** | 何时、哪些文件入索引；可审计 | manifest 后续 |
| P3 | **只读 API 拉 BOM 快照** | 定时 HTTP 拉 `.db` 到本地再 `SOVEREIGN_BOM_DB` | H 柱延伸 |
| P3 | **检索置信拒答** | 距离过差则明确拒答，不编造 | RAG 阈值 |
| — | ODBC / 实时 ERP | 仍 Phase 2 外或 15+ | 未做 |

## 与公众号

- **14 主文**：P0 已做「外部只读 BOM」（数从哪来）。
- 上表 P1～P3 适合写成 **能力篇**（一篇可含多项），不按 env 拆篇。

## 本文件维护

完成一项 → 移到「已实践」；新想法先进「尚未实践」并标优先级，再写代码/ runbook。