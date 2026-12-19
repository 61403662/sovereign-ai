# 专题稿 · 本机 QLoRA 一扇窗（P1 动手）— 制作清单

**状态：待发（专题 027；须在 GPU 窗口跑通实录后发表）**

| 中文标题（拟） | 主权 AI 专题：本机 QLoRA 一扇窗——训 adapter、挂 Ollama、跑探针 C |
| 正文 | `027-p1-qlora-hands-on-wechat-body.txt` |
| Runbook | `027-qlora-train-runbook.md` |
| Deploy 清单 | `027-deploy-verification.md` |
| 实录 | `027-qlora-walkthrough-transcript.md` |
| 前篇 | **024** 规矩 · **025** 探针 A/B · **026** 已发 https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg |

## 029–030 发布归档

- 029 · 转换排错：[主权 AI 训练专题：从 LoRA 到 GGUF——踩过的坑和解决办法](https://mp.weixin.qq.com/s/cXe5RQcnYeFgiujFdh64_Q) · [正文存档](029-qlora-converter-troubleshooting-wechat-body.txt)。
- 030 · 部署排错：[主权 AI 训练专题：Ollama 导入成功，为什么还在吐乱码？](https://mp.weixin.qq.com/s/lIYaWYq_AWegDBKbaNU6dA) · [正文存档](030-ollama-gguf-troubleshooting-wechat-body.txt)。

## 定性

- **本事**：脱敏 jsonl → 离线 QLoRA → Ollama **ADAPTER** 具名 tag → 探针 **阶段 C** → **13/13** 训后门禁。  
- **不是**：企业全量微调课、云训练推广、改 BOM/SQL 数字。

## 配图

| 图 | 命令 | 正文位置 | 输出 | 状态 |
|----|------|----------|------|------|
| 封面 | `render-wechat-027-cover.py`（待建，AI-15 版式） | 头图 | `wechat-ready-027/cover.jpg` | [ ] |
| 图1 | `render-wechat-027-fig1.py`（待建） | **§一** 全流程链 | `wechat-ready-027/fig1.jpg` | [ ] |
| 图2 | `render-wechat-027-fig2.py`（待建） | **§六** B/C + 失败作废 | `wechat-ready-027/fig2.jpg` | [ ] |

一键（脚本齐后）：`python scripts/render-wechat-027-cover.py && python scripts/render-wechat-027-fig1.py && python scripts/render-wechat-027-fig2.py && python scripts/prepare-wechat-images.py 027`

## Deploy 验证（发表门槛）

详见 **[`027-deploy-verification.md`](027-deploy-verification.md)**。

| 级别 | 内容 |
|------|------|
| **必做** | 训前 + 训后 **`deploy-verify-p1-baseline.cmd`** **13/13** |
| **必做** | QLoRA + **`ollama create`** 新 tag |
| **必做** | **`p1-weight-rule-probe.ps1 -Phase after-adapter`**（ZT- · 无引用） |
| **必记** | **`027-qlora-walkthrough-transcript.md`** 全表 |

## Deploy 记录

- [ ] 训前 baseline 13/13  
- [ ] 训练记录（GPU、VRAM、框架、epoch）  
- [ ] adapter **Ollama tag** 名  
- [ ] 探针 C 一句判读（ZT- + 无引用）  
- [ ] 训后 baseline 13/13  
- [ ] `git rev`（Deploy 机）  

## 待发 checklist

- [x] 正文改稿（接 **026 已发**；图1/图2 占位；表格改图）  
- [x] Runbook · **027-deploy-verification.md**  
- [x] **026** 已发、互链  
- [ ] GPU 实录填满 `027-qlora-walkthrough-transcript.md`  
- [ ] 封面 / 图1 / 图2  
- [ ] 发表、回填 `SERIES-ARTICLE-MAP.md`  

## 与 P1 能力表

- 完成 **P1** 链：**024 概念 → 025 例子 → 026 来源（已发）→ 027 动手（本篇）**。