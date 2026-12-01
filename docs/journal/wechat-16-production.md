# 主权 AI-16 公众号制作清单（内部）

**状态：Deploy 已验收（2026-12-01）· 待发公众号**

母稿：`016-formal-corpus.md` · 正文：`016-wechat-body.txt` · 篇序：A3

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-16：哪些 md 进了向量库 |
| **摘要** | ingest_manifest.json + ingest --status；health 摘要 |

## 发文前

- [x] Deploy：ingest 182 chunks · manifest 行 · ingest-status 6 files · eval-all 13/13
- [ ] （可选）touch md → stale → re-ingest
- [x] health：`ingest_manifest: true`，chunks=182，files=6
- [ ] 配图：图1 三列对照 · 图2 status · 图3 实拍（**截图脱敏**：勿露 `coop-*` / 内网 plan 真实文件名，可只拍 `incoming-inspection-sample.md` 行或打码）

## 验收记录（Deploy）

- `ingested_at`: 2026-12-01T13:15:02Z
- `stale_on_disk`: none

## 跟做最短路径

```powershell
git pull
.\scripts\ingest.cmd
.\scripts\ingest-status.cmd
.\scripts\eval-all.cmd
```