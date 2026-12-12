# 专题稿 · 本机 QLoRA 一扇窗（P1 动手）— 制作清单

**状态：规划（专题 027；须在 GPU 窗口跑通后发表）**

| 中文标题（拟） | 主权 AI 专题：本机 QLoRA 一扇窗 |
| 正文 | `027-p1-qlora-hands-on-wechat-body.txt` |
| Runbook | `027-qlora-train-runbook.md` |
| 实录 | `027-qlora-walkthrough-transcript.md` |
| 前篇 | **024** 规矩 · **025** 探针 A/B · **026** 来源辨析（建议 **026 先发或同期**，文末互链） |

## 定性

- **本事**：脱敏 jsonl → 离线 QLoRA → Ollama **ADAPTER** 具名 tag → 探针 **阶段 C** → **13/13** 训后门禁。  
- **不是**：企业全量微调课、云训练推广、改 BOM/SQL 数字。

## 封面

（待）`scripts/render-wechat-027-cover.py` → `prepare-wechat-images.py 027`；可先手制 `assets/wechat-ready-027/`。

## Deploy 验证（发表门槛）

| 级别 | 内容 |
|------|------|
| **必做** | 训前 **`deploy-verify-p1-baseline.cmd`** **13/13** |
| **必做** | QLoRA 训通 + **`ollama create`** 新 tag（不覆盖生产） |
| **必做** | raw 无探针 md + **`ingest --prune`** + **`p1-weight-rule-probe.ps1 -Phase after-adapter`** 通过 |
| **必做** | 训后 **`deploy-verify-p1-baseline.cmd`** **13/13** |
| **必记** | GPU / VRAM / 框架 / adapter tag / `git log -1` → **`027-qlora-walkthrough-transcript.md`** |

## Deploy 记录

- [ ] 训前 baseline 13/13  
- [ ] 训练记录（GPU、VRAM、框架、epoch）  
- [ ] adapter **Ollama tag** 名  
- [ ] 探针 C 一句判读（ZT- + 无引用）  
- [ ] 训后 baseline 13/13  
- [ ] `git rev`（Deploy 机）  

## 待发

- [x] 正文骨架（实录占位，GPU 后替换 §七）  
- [x] Runbook  
- [ ] 封面  
- [ ] **025、026 发表后**（或 026 文末已链 027）再发 027  
- [ ] 回填 `SERIES-ARTICLE-MAP.md` 链接  

## 与 P1 能力表

- 完成 **P1** 链：**024 概念 → 025 例子 → 026 来源 → 027 动手**。