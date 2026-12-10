# 专题稿 · 微调边界（P1）— 制作清单

**状态：待发（专题 024，非 AI-22 主编号）**

| 中文标题（拟） | 主权 AI 专题：什么时候微调，什么时候只改索引？ |
| 能力 ID | **P1**（微调 / QLoRA / PEFT — 边界长文） |
| 正文 | `024-finetune-topic-wechat-body.txt` |

## 定性

- **本事**：改权重 vs 改索引；价钱仍信 SQL；eval 门禁。  
- **不是**：训练教程、云厂商微调广告。  
- **代码**：主仓库可无训练脚本；若后续加 `finetune`，须挂 eval 与 health 扩展。

## 封面

| 项 | 说明 |
|----|------|
| 生成 | `python scripts/render-wechat-024-cover.py` |
| 公众号 | `assets/wechat-ready-024/cover.jpg`（`prepare-wechat-images.py 024`） |

## Deploy 验收（发文前 / 谈微调前）

在 **E:\sovereign-ai-repo**（Ollama 已起、已 ingest 过样例）：

```powershell
git pull
.\scripts\deploy-verify-p1-baseline.cmd
```

通过即：**preflight → health → ingest-status → eval-all** 全绿。这是 **024** 里「训前训后都要 eval」的 **训前快照**；日后若加 LoRA，同一命令再跑一遍对比。

快速体检（不跑 Ollama 问答）：`.\scripts\deploy-verify-p1-baseline.ps1 -SkipEval`

记录建议：把终端里 **health 的 models 块**、**eval-all 摘要**复制进 `docs/journal/wechat-024-finetune-production.md` 下方「Deploy 记录」。

### Deploy 记录

- [x] **2026-12-10** · `15cb2b6`
- [x] `deploy-verify-p1-baseline.cmd` 退出码 0
- [x] chat=`qwen2.5:7b-instruct-q4_K_M` embed=`nomic-embed-text` · chroma **182** chunks · manifest **6** files · stale none
- [x] **eval-all 13/13**（`qa.sample.jsonl` 7/7 + `fan_qa.example.jsonl` 6/6）— 微调前基线

## 待发

- [x] 正文 + 制作清单  
- [x] 封面 `wechat-ready-024/cover.jpg`  
- [x] `deploy-verify-p1-baseline.cmd`  
- [x] Deploy 跑通基线并勾选上节记录  
- [ ] 后台发表、链接回填 `SERIES-ARTICLE-MAP.md`