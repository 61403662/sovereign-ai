# 专题稿 · 主权调整四例（接 024）— 制作清单

**状态：预告后续稿（专题 025，接 024；暂不发）**

| 中文标题（拟） | 主权AI：五条调整路径 |
| 正文 | `025-sovereign-adjust-examples-wechat-body.txt` |
| 前篇 | **024** 决策树 · `024-finetune-topic-wechat-body.txt` |

## 定性

- **本事**：**图1** 五层对照 + **图2** 本机 walkthrough PASS；**正文不写分例长文**（细节在 `025-deploy-walkthrough-transcript.md`）。  
- **不是**：LoRA 训练实操（见专题 **027**）。

## 封面与正文图

| 图 | 生成 | 正文位置 | 发布路径 |
|----|------|----------|----------|
| 封面 | `python scripts/render-wechat-025-cover.py` | 头图（**AI-15** 版式 1280×720） | `wechat-ready-025/cover.jpg` |
| 图1 | `python scripts/render-wechat-025-fig1.py` | **§一**（替代表格） | `wechat-ready-025/fig1.jpg` |
| 图2 | `python scripts/render-wechat-025-fig2.py` | **§二**（五条路本机 PASS） | `wechat-ready-025/fig2.jpg` |

一键：`python scripts/render-wechat-025-cover.py && python scripts/render-wechat-025-fig1.py && python scripts/render-wechat-025-fig2.py && python scripts/prepare-wechat-images.py 025`

## Deploy 验证（对照正文例 1～5 + 算力）

完整清单：**[`025-deploy-verification.md`](025-deploy-verification.md)**  

| 级别 | 内容 |
|------|------|
| **必做** | `deploy-verify-p1-baseline.cmd` → **13/13** |
| **发文前建议** | `deploy-verify-025-walkthrough.cmd`（例 1～4 + 探针 A/B，自动复原） |
| **027 前置** | 例 5 阶段 C + QLoRA（GPU 窗口；runbook **`027-qlora-train-runbook.md`**） |

## Deploy 记录

- [x] **2026-12-11** · `E:\sovereign-ai-repo` · `deploy-verify-p1-baseline.cmd` 退出码 0（实拍归档）  
- [x] chat=`qwen2.5:7b-instruct-q4_K_M` embed=`nomic-embed-text` · chroma **182** chunks · manifest **6** files · stale **none**  
- [x] **eval-all 13/13**（qa 7/7 + fan 6/6）— **025 门禁 0 通过**  
- [x] **`deploy-verify-025-walkthrough` exit=0**（2026-12-11/12 · EX1～EX5 + 收尾 baseline；日志中文若乱码见下）  
- [ ] `git rev`（Deploy 机 `git log -1 --oneline` 补一行）  
- [x] 摘要已写 `025-deploy-walkthrough-transcript.md`（exit=0 · 13/13 · EX1～5 表）  
- [ ] **027**：GPU 型号 / 峰值 VRAM / adapter tag / 探针 C / after-adapter baseline（见 `wechat-027-qlora-production.md`）  

**日志乱码说明**：用 `cmd *> file` 时 eval 问句在记事本里可能显示为 `澶栬…`，是 **PowerShell 捕获编码** 问题；**PASS 与 13/13 仍有效**。新版 cmd 内置 `--log` 写 UTF-8。

**health 快照要点**：`sql_nl_format: false`，`rag_max_distance: null`，`ask_audit: false`，Ollama `127.0.0.1:11434` local_only=False。

## 待发

- [x] 正文草稿（随 024 **文末预告** 对外；公众号 **后发**）
- [x] 封面稿 `wechat-ready-025/cover.jpg`（发表前可再改）
- [x] **024 已发**（https://mp.weixin.qq.com/s/X_qZ7md1zz0WcvnWl3o4Lw）— 可开始润色 025、Deploy 实拍补一句
- [ ] 发表、回填 `SERIES-ARTICLE-MAP.md`  
- [x] 文末预告 **026**（来源辨析；见 `026-answer-source-vs-weights-wechat-body.txt`）