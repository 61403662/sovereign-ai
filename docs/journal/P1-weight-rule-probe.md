# P1 · 训规矩 → 删文档 → 测权重（探针协议）

**目的**：区分规矩是 **还在索引里**，还是已经 **写进 adapter 权重**。接 **024** D 层与图3 门禁；**不替代** `eval-all` 13/13（价钱仍只信 SQL）。

## 探针规矩（虚构）

- 样例文档：`data/samples/p1-synthetic-train-rule.md`  
- 专属标记：**`ZT-` 批号前缀**（问句里带 **「P1 探针」**，避免和 `incoming-inspection-sample.md` 的 7 题混淆）

## 三阶段

| 阶段 | 索引里有无该 md | 用什么模型 | 跑哪份 eval | 期望 |
|------|------------------|------------|-------------|------|
| **A** | 有（拷入 `data/raw` 后 ingest） | 基座 | `p1_weight_rule_probe.with_doc.example.jsonl` | 答出 `ZT-`，**有引用** 探针 md |
| **B** | **已删** 且 `ingest --prune` | 基座（无 adapter） | `p1_weight_rule_probe.after_doc_removed.base.example.jsonl` | **不出现** `ZT-`；宜诚实拒答 |
| **C** | 不访问索引 | **训后模型** | `p1_weight_rule_probe.after_doc_removed.adapter.example.jsonl` + `--model-only` | 只发送问句，检查能否答出规矩 |

**判读**

- B 过、C 过：**训练把规矩烙进权重**（你描述的实验成立）。  
- B 不过（仍吐 `ZT-`）：可能未 prune、文档仍在、或模型胡编 — 先查 `ingest-status`。  
- C 不过、B 过：先核对评测打印的模型 tag，再检查训后模型是否能回答原题与改写题。
- **无论哪阶段**：`deploy-verify-p1-baseline.cmd` / **fan 价钱题** 必须仍 **26.7 / 26.8**；训出会改数的 adapter **作废**。

## 算力（与 Ollama 推理分开）

- **QLoRA 训练**通常需要 **NVIDIA GPU**（7B 小实验常见 **8 GB+ VRAM**）；与 **Ollama** 同时占显存易 OOM，建议 **停 Ollama 或换机训练**，训完再导入具名 tag 做阶段 C。  
- **门禁 eval-all** 是 **推理负载**（13 次 ask）；详表见 **`025-deploy-verification.md` → 微调时的算力使用**。

## 操作顺序（Deploy）

```powershell
# 0) 训前门禁
.\scripts\deploy-verify-p1-baseline.cmd

# 1) 阶段 A — 文档仅在 RAG
copy data\samples\p1-synthetic-train-rule.md data\raw\
.\scripts\ingest.cmd
.\.venv\Scripts\python.exe -m sovereign_ai.eval eval\p1_weight_rule_probe.with_doc.example.jsonl

# 2) 用脱敏语料训 LoRA（本仓库只提供样例，不绑训练框架）
#    data\finetune\p1_synthetic_rule.train.example.jsonl
#    → 你的 QLoRA 流水线 → Ollama 具名 tag（勿覆盖生产 tag）

# 3) 阶段 B — 从索引抹掉规矩
del data\raw\p1-synthetic-train-rule.md
.\scripts\ingest.cmd --prune   # 或 ingest.ps1 等价参数
.\scripts\ingest-status.cmd
.\.venv\Scripts\python.exe -m sovereign_ai.eval eval\p1_weight_rule_probe.after_doc_removed.base.example.jsonl

# 4) 阶段 C — 换 models.yaml 指向训后 tag，再做无检索评测
.\scripts\p1-weight-rule-probe.cmd -Phase after-adapter
# C 通过后，独立验收生产 SQL / RAG 路径
.\scripts\deploy-verify-p1-baseline.cmd
```

阶段 C 不走应用 `ask`：正常 RAG 会要求只按检索上下文作答，检索命中时还会生成引用。无检索的 C 用来检验权重召回，不代表生产 RAG 会在没有文档时回答相同问题。`-Phase all` 不会自动切换模型或索引，不能代替按阶段布置的实验。

## 公众号正文（025）

读者向说明见 **`025-sovereign-adjust-examples-wechat-body.txt` 第一节 + 例 5**；已发 **024** 读者以 025 补读「训练改的是什么」。

## 主权含义（写进文里用）

- **故意**把少数「固定话术 / 登记格式」训进权重、并从文档下架 — 等价于接受 **无引用不可审计**；只适合 **你明确允许 offline 记牢** 的条目。  
- **规程正文、价钱、可变更数** 仍应 **只信 ingest + SQL**；探针只证明 **D 层能起作用**，不是鼓励用 LoRA 背全库。

## 与 025 / 026 / 027

- **025** 例 1～5（探针 **A/B** 实录；**不训** LoRA）。  
- **026** 专文：运行时 **不自动判别** 数据 vs 权重；如何用 route、citations、探针做运维判断（`026-answer-source-vs-weights-wechat-body.txt`）。  
- **027** 动手篇：QLoRA 训练 + Ollama **ADAPTER** 具名 tag + 探针 **阶段 C**（`027-p1-qlora-hands-on-wechat-body.txt`，逐步见 `027-qlora-train-runbook.md`）。