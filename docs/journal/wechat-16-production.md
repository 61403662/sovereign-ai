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
- [x] 配图初稿入仓：`assets/sovereign-ai-16-*.jpg`（**图3 建议换 Deploy 实拍，脱敏**）

## 配图

| 图 | 文件 | 位置 | 说明 |
|----|------|------|------|
| 封面 | `sovereign-ai-16-cover-v1.jpg` | 头图 | 16 + 三列核对 |
| 图1 | `sovereign-ai-16-fig1.jpg` | §一 | **主权 AI 的三大支柱**（勿用「微信版」字样） |
| 图2 | `sovereign-ai-16-fig2.jpg` | §二 | 示意（可换 Manifest + status 实拍） |
| 图5 | `sovereign-ai-16-fig5.jpg` | §四 | 边界 |
| 图3 | **自实拍** | §三 | 182 chunks / health `ingest_manifest_*`，路径打码 |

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