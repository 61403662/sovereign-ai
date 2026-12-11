# 专题稿 · 微调边界（P1）— 制作清单

**状态：已发表（专题 024，非 AI-22 主编号）**  
**链接**：https://mp.weixin.qq.com/s/X_qZ7md1zz0WcvnWl3o4Lw  

**读者补读**：已发正文 D 节偏决策顺序；「训练改的是什么」在 **025** 第一节与例 5 写透（仓库 `025-sovereign-adjust-examples-wechat-body.txt`）。

| 中文标题（拟） | 主权 AI：关于主权 AI 的调整 |
| 能力 ID | **P1**（微调 / QLoRA / PEFT — 边界长文） |
| 正文 | `024-finetune-topic-wechat-body.txt`（公众号：**摘要** → 正文一至五 → **下篇预告** → 仓库链接；无编者按） |

## 定性

- **结构**：概念篇——开篇 → 为何要调 → 手段谱系 → 症状 A→D → QLoRA 四条规矩 → 本篇/下篇分工 + 025 预告。  
- **不是**：QLoRA 训练课；**不钩** 主系列编号（无 AI-xx / 01～21 依赖）。  
- **本事**：改权重 vs 改索引；数字仍信库；eval 门禁。**025** 承接实践与仓库命令。  
- **代码**：主仓库可无训练脚本；若后续加 `finetune`，须挂 eval 与 health 扩展。

## 封面

| 项 | 说明 |
|----|------|
| 底图 | `assets/sovereign-ai-024-cover-bg.jpg`（可用 `assets/cover-bg.jpg` 覆盖后重跑） |
| 生成 | `python scripts/render-wechat-024-cover.py`（底图 + 左上/右下文字；无底图时走 `wechat024_cover_scene.py`） |
| 版式地图 | `python scripts/render-wechat-024-cover-layout-map.py` → `assets/sovereign-ai-024-cover-layout-map.jpg`（编辑对照，不上公众号） |
| 公众号 | `assets/wechat-ready-024/cover.jpg`（`prepare-wechat-images.py 024`） |

## 插图

| 图 | 生成 | 粘贴位 | 导出 |
|----|------|--------|------|
| 图1 | `python scripts/render-wechat-024-fig1.py` | 第二节（替代表格） | `wechat-ready-024/fig1.jpg` |
| 图2 | `python scripts/render-wechat-024-fig2.py` | 第三节开篇 | `wechat-ready-024/fig2.jpg` |
| 图3 | `python scripts/render-wechat-024-fig3.py` | 第四节开篇 | `wechat-ready-024/fig3.jpg` |

一键：`python scripts/render-wechat-024-fig1.py && python scripts/render-wechat-024-fig2.py && python scripts/render-wechat-024-fig3.py && python scripts/prepare-wechat-images.py 024`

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

## 发表记录

- [x] 正文 + 制作清单  
- [x] 封面 `wechat-ready-024/cover.jpg`  
- [x] `deploy-verify-p1-baseline.cmd`  
- [x] Deploy 跑通基线并勾选上节记录  
- [x] 后台发表、链接回填 `SERIES-ARTICLE-MAP.md`（2025-12-10）
- [x] 文末 **下篇预告**（025 例子篇，仓库草稿，随 024 同期发出预告文案即可）

## 与 025 关系

- **024**：**概念**（决策 + 手段 + LoRA 边界），正文不写逐步实操。  
- **025**：**实践**（四个 eval 例子）；草稿 `025-sovereign-adjust-examples-wechat-body.txt`，**不在 024 同期发**。