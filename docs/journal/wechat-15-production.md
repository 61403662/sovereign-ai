# 主权 AI-15 公众号制作清单（内部）

**状态：Deploy 已验收（2025-11-30）· 待发公众号**

母稿：`015-formal-corpus.md` · 正文：`015-wechat-body.txt` · 篇序：`SERIES-ARTICLE-MAP.md`（A2）

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-15：推理留在本机 |
| **摘要** | health 露出 Ollama 与模型；可选 SOVEREIGN_OLLAMA_LOCAL_ONLY 拒非环回 |

## 发文前

- [x] Deploy：`ollama-boundary-check.cmd`、`eval-all` 13/13
- [x] health 实拍：`ollama_*`、`rag_collection`（127.0.0.1:11434 · default · local_ok true）
- [ ] （可选）LOCAL_ONLY misconfig 截图后恢复
- [x] 配图初稿入仓：`assets/sovereign-ai-15-*.jpg`（**图3 建议换 Deploy health + eval-all 实拍**）

## 配图

| 图 | 文件 | 正文位置 | 说明 |
|----|------|----------|------|
| 封面 | `assets/sovereign-ai-15-cover-v1.jpg` | 推文头图 | 主副标题 + 数据/推理对称 |
| 图1 | `assets/sovereign-ai-15-fig1.jpg` | §一 | 14 BOM vs 15 Ollama |
| 图2 | `assets/sovereign-ai-15-fig2.jpg` | §二 | health 示意（**可换你 Invoke-RestMethod 实拍**） |
| 图5 | `assets/sovereign-ai-15-fig5.jpg` | §四边界 | 不做项 |
| 图3 | **自实拍** | §三 | health JSON 整屏 + 可选 eval-all 13/13 |

## 发布后

- [ ] 公众号链接记入本文件
- [ ] `SOVEREIGN-CAPABILITIES.md` 将 A2 标为已实践
- [ ] 下一实践：**A3 / AI-16** ingest manifest

## 跟做最短路径

```powershell
git pull
.\scripts\ollama-boundary-check.cmd
Invoke-RestMethod http://127.0.0.1:8787/health | ConvertTo-Json -Depth 4
.\scripts\eval-all.cmd
```