# 主权 AI-16 公众号制作清单（内部）

**状态：待 Deploy 验收 / 待发**

母稿：`016-formal-corpus.md` · 正文：`016-wechat-body.txt` · 篇序：A3

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-16：哪些 md 进了向量库 |
| **摘要** | ingest_manifest.json + ingest --status；health 摘要 |

## 发文前

- [ ] Deploy：ingest → manifest 行 → ingest-status → eval-all 13/13
- [ ] （可选）touch md → stale → re-ingest
- [ ] health：`ingest_manifest: true`
- [ ] 配图：图1 三列对照 · 图2 status · 图3 实拍

## 跟做最短路径

```powershell
git pull
.\scripts\ingest.cmd
.\scripts\ingest-status.cmd
.\scripts\eval-all.cmd
```