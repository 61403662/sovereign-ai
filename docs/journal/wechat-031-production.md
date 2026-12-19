# 专题稿 · 单问答对，应用却 0/2（P1 链收尾）— 制作清单

**状态：成稿待发（专题 031；正文 + 封面 + 4 图齐备，待上传发表）**

| 中文标题 | 主权 AI 训练专题：模型单问答对了，为什么应用里还是 0/2？ |
|----------|----------------------------------------------------------|
| 正文 | `031-application-stage-c-zero-wechat-body.txt` |
| 前篇 | **030** 排障篇（已发）https://mp.weixin.qq.com/s/lIYaWYq_AWegDBKbaNU6dA |
| 探针协议 | `P1-weight-rule-probe.md`（A/B/C 三阶段定义） |
| 复现 runbook | `027-qlora-train-runbook.md` |

## 定性

- **核心结论**：模型没有忘；最初是**评测走错了路径**——把本该无检索直问权重的探针题误跑进了普通 RAG。换回无检索权重探针后两题 2/2，原应用回归另跑 13/13，三个结果分开讲。
- **不是**：模型故障、脚本错误，也不是「应用边界验证通过」——0/2 是评测事故，不能当设计成果。
- **扣题**：主权 AI 讲的是可验证——结果要能复现、路径要能说清、事故要能认出来；规矩要可引用、可下架、可审计。

## 技术事实（已核实代码与实录）

- **三个结果分开**（见 `027-qlora-walkthrough-transcript.md`）：无检索探针 C **2/2**（`--model-only`，权重含 ZT-）；原应用回归 `deploy-verify-p1-baseline.cmd` **13/13**（RAG 7/7 + SQL 6/6）；把权重探针误跑进普通 RAG 得 **0/2**。
- **0/2 的两题失败原因不同**（见 `eval/p1_weight_rule_probe.after_doc_removed.adapter.example.jsonl`）：第一题「到货批号前缀？」考主动说出 ZT-，探针 md 已删、索引无 ZT- → 缺 ZT-；第二题「没有 ZT- 前缀能入库吗？」题面已带 ZT-，考答出「不得/不能入库」且无引用，普通 RAG 带回「外观检查」引用 → 因引用失败。两题均要求无引用。
- **拒答门禁本次未开启**：日志 `rag_reject_enabled: false`，`rag_max_distance` 默认 null（见 `017-formal-corpus.md`、`rag_reject.py`）。距离超阈值拒答只能作可选机制介绍，不能解释本次 0/2，复现步骤也不保证固定拒答句。
- **030 单问 ≠ 031 评测**：030 是 Ollama 手工单问，031 两题是 eval 判分，不是同一次测试。
- 应用 `ask` 的 `SYSTEM_PROMPT` 仅按检索上下文作答（见 `sovereign_ai/ask/runner.py`），但它不是本次 0/2 的成因，不得写成「口径拒绝采信权重」。

## 配图

| 图 | 来源 | 正文位置 | 输出 | 状态 |
|----|------|----------|------|------|
| 封面 | AI 生成背景 + `render-wechat-031-cover.py` 叠字 | 头图 | `wechat-ready-031/cover.jpg`（900×506，约 72KB） | [x] |
| 图1 | `render-wechat-031-figures.py` · fig1 | 开篇 | `wechat-ready-031/fig1.jpg` | [x] |
| 图2 | 同上 · fig2 | §一 | `wechat-ready-031/fig2.jpg` | [x] |
| 图3 | 同上 · fig3 | §二 | `wechat-ready-031/fig3.jpg` | [x] |
| 图4 | 同上 · fig4 | §三 | `wechat-ready-031/fig4.jpg` | [x] |

一键重生成：`python scripts/render-wechat-031-figures.py && python scripts/render-wechat-031-cover.py`
封面源图（可留档）：`wechat-ready-031/cover-bg-v4.png`（主图靠右、左侧留白；芯片里的琥珀节点 = 权重里的规矩还在 → 分叉路口：上方灰面板带✗ = 误跑普通 RAG 的 0/2，下方两块亮面板带✓ = 无检索探针 2/2 + 应用回归 13/13）。叠字按 030 版式：900 基准、标题 40px 落左侧留白，不压主图。

## 待发 checklist

- [x] 正文（接 030 已发；4 图占位对应成品）
- [x] 封面 / 图1 / 图2 / 图3 / 图4
- [x] 文末互链（030 + P1 协议 + runbook + 仓库）
- [ ] 发表、回填 `SERIES-ARTICLE-MAP.md` 的 031 链接
- [ ] 发表后在 `wechat-027-qlora-production.md` 的「029–030 发布归档」追加 031 条目

## 与 P1 能力表

- 完成 **P1** 链收尾：**024 概念 → 025 例子 → 026 来源 → 027–030 动手/训练/转换/导入 → 031 评测路径辨析**。
- 收尾语：结果要能复现，路径要能说清，事故要能认出来——把路径摆正，才是把主权握在自己手里。
