# 主权 AI-15 公众号制作清单（内部）

**状态：已发布（2025-11-30）**

母稿：`015-formal-corpus.md` · 正文：`015-wechat-body.txt` · 篇序：`SERIES-ARTICLE-MAP.md`（A2）

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-15：问答连的是哪台 Ollama |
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

- [x] 公众号：https://mp.weixin.qq.com/s/0qXm1Va-3emtTrW_C0kOTA
- [x] `SOVEREIGN-CAPABILITIES.md` A2 / S12 已实践
- [x] 下一篇 **AI-16** 已发：https://mp.weixin.qq.com/s/aMe43e0BffDds6qguVrpRQ

## 跟做最短路径

```powershell
git pull
.\scripts\ollama-boundary-check.cmd
Invoke-RestMethod http://127.0.0.1:8787/health | ConvertTo-Json -Depth 4
.\scripts\eval-all.cmd
```