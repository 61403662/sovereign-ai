# 专题稿 · 单问答对，应用却 0/2（P1 链收尾）— 制作清单

**状态：成稿待发（专题 031；正文 + 封面 + 4 图齐备，待上传发表）**

| 中文标题 | 主权 AI 训练专题：模型单问答对了，为什么应用里还是 0/2？ |
|----------|----------------------------------------------------------|
| 正文 | `031-application-stage-c-zero-wechat-body.txt` |
| 前篇 | **030** 排障篇（已发）https://mp.weixin.qq.com/s/lIYaWYq_AWegDBKbaNU6dA |
| 探针协议 | `P1-weight-rule-probe.md`（A/B/C 三阶段定义） |
| 复现 runbook | `027-qlora-train-runbook.md` |

## 定性

- **本事**：分清「权重记忆」与「应用口径」——单问 2/2 证明训练有效，应用 0/2 证明下架的规矩不采信；两者不矛盾，是主权 AI 的可验证边界。
- **不是**：模型故障、脚本错误、鼓励用 LoRA 背全库。
- **扣题**：数据从哪来、谁说了算——规矩要可引用、可下架、可审计，才谈得上可控。

## 技术事实（已核实代码）

- 探针阶段 C 用 `--model-only`，问题原文直发模型、无检索上下文 → 权重含 ZT- → 2/2。见 `sovereign_ai/eval/qa_runner.py` 的 `_make_model_only_ask`。
- 应用 `ask` 走 `SYSTEM_PROMPT`（仅按检索上下文作答、不足则说「上下文未包含相关信息」）+ `should_reject_rag` 距离门禁。见 `sovereign_ai/ask/runner.py`、`rag_reject.py`。
- 探针 md 在阶段 B 已从 `data/raw` 删除并 `ingest --prune`，索引无 ZT- → 应用两题判不过 → 0/2。
- 探针题见 `eval/p1_weight_rule_probe.*.example.jsonl`。

## 配图

| 图 | 来源 | 正文位置 | 输出 | 状态 |
|----|------|----------|------|------|
| 封面 | AI 生成背景 + `render-wechat-031-cover.py` 叠字 | 头图 | `wechat-ready-031/cover.jpg`（900×506，约 72KB） | [x] |
| 图1 | `render-wechat-031-figures.py` · fig1 | 开篇 | `wechat-ready-031/fig1.jpg` | [x] |
| 图2 | 同上 · fig2 | §一 | `wechat-ready-031/fig2.jpg` | [x] |
| 图3 | 同上 · fig3 | §二 | `wechat-ready-031/fig3.jpg` | [x] |
| 图4 | 同上 · fig4 | §三 | `wechat-ready-031/fig4.jpg` | [x] |

一键重生成：`python scripts/render-wechat-031-figures.py && python scripts/render-wechat-031-cover.py`
封面源图（可留档）：`wechat-ready-031/cover-bg-v3.png`（主图靠右、左侧留白；芯片存规则 → 上光束直通✓/下光束被应用闸门挡住、回答框空 = 单问 2/2、应用 0/2）。叠字按 030 版式：900 基准、标题 40px 落左侧留白，不压主图。

## 待发 checklist

- [x] 正文（接 030 已发；4 图占位对应成品）
- [x] 封面 / 图1 / 图2 / 图3 / 图4
- [x] 文末互链（030 + P1 协议 + runbook + 仓库）
- [ ] 发表、回填 `SERIES-ARTICLE-MAP.md` 的 031 链接
- [ ] 发表后在 `wechat-027-qlora-production.md` 的「029–030 发布归档」追加 031 条目

## 与 P1 能力表

- 完成 **P1** 链收尾：**024 概念 → 025 例子 → 026 来源 → 027–030 动手/训练/转换/导入 → 031 口径边界**。
- 收尾语：能训练、能验证、也能管住，才算把主权握在自己手里。
