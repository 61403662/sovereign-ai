# 025 · Deploy 验证清单（对照正文五条例子）

**环境**：`E:\sovereign-ai-repo`（或 WSL 等价路径），Ollama 已起，已完成 Phase 1 ingest（`data\raw` 含 `incoming-inspection-sample.md`）。

**原则**：发文前至少完成 **门禁 0**；例 1～4 建议各实拍一轮（或记入「Deploy 记录」）；例 5 / 真微调另需 **算力段** 与探针三阶段。

---

## 检验样例 md 坏了 / EX1 找不到「5 件」

```powershell
.\scripts\restore-incoming-inspection-sample.cmd
```

从 `data\samples\incoming-inspection-sample.md` 覆盖 `data\raw\` 同名文件并 **re-ingest**（勿用乱码或改乱的版本做 eval）。

## 一条龙（例 1～4 + 探针 A/B）

```powershell
.\scripts\deploy-verify-025-walkthrough.cmd
```

逻辑在 **`scripts/deploy_verify_025_walkthrough.py`**（UTF-8），避免 WinPS 5.1 把含中文的 `.ps1` 按 GBK 解析报 ParserError。

`deploy-verify-025-walkthrough.cmd` 会写 **`storage\logs\025-walkthrough-last.txt`**（UTF-8）。勿用 `*>` 重定向覆盖该日志——在中文 Windows 上会把问句显示成乱码，但 **不影响 exit 码与 13/13**。

```powershell
.\scripts\deploy-verify-025-walkthrough.cmd
# 或
.\.venv\Scripts\python.exe scripts\deploy_verify_025_walkthrough.py --log storage\logs\025-walkthrough-last.txt
```

自动执行各例并 **复原** `incoming-inspection-sample.md`（5 件），末尾 **复跑 P1 baseline**。日志：`storage\logs\025-walkthrough-last.txt`（自建 `logs` 目录）。

**不含** QLoRA 训练与探针阶段 C；训完 adapter 后手动：`p1-weight-rule-probe.ps1 -Phase after-adapter`。

---

## 门禁 0 · 训前 / 发文前基线（必做）

与 **024**、**025 前提** 相同：

```powershell
cd E:\sovereign-ai-repo
git pull
.\scripts\deploy-verify-p1-baseline.cmd
```

| 步骤 | 证明什么 |
|------|----------|
| `sovereign-preflight` | 配置、库、Chroma、Ollama 模型齐 |
| `sovereign-health` | `models.yaml`、BOM 路径、ingest manifest 可核对 |
| `ingest-status` | `stale_on_disk: none`（或你知道原因并已处理） |
| `eval-all` | **13/13**（7 RAG + 6 fan SQL） |

**存档**（写入 `wechat-025-adjust-examples-production.md` → Deploy 记录）：日期、git rev、chat/embed 模型名、chroma chunk 数、eval 摘要。

快速体检（不跑 Ollama 问答）：`deploy-verify-p1-baseline.ps1 -SkipEval` — **不能**当作 025 发文门禁通过。

---

## 例 1 · re-ingest（索引，不动权重）

| 项 | Deploy 动作 | 通过标准 |
|----|-------------|----------|
| 造症状 | 改 `data\raw\incoming-inspection-sample.md` 一句（如抽检件数），**先不** ingest | `ingest-status` 出现 **stale_on_disk** |
| 调整 | `.\scripts\ingest.cmd` | stale 消失 |
| 验收 | `ask` 对应问句 + `eval-all` | L2 **PASS**；答案 **引用** 该 md |

**复原**：改回与 `eval/qa.sample.jsonl` 一致的内容后 **再 ingest**，并再跑 **门禁 0**。

---

## 例 2 · 拒答阈（配置，不动权重）

| 项 | Deploy 动作 | 通过标准 |
|----|-------------|----------|
| 症状 | `ask "火星上风机检验标准是什么？"` | 若胡编，说明拒答未开或阈太松 |
| 调整 | `config\rag.yaml` 设 `rag_max_distance`，或临时 `$env:SOVEREIGN_RAG_MAX_DISTANCE`；`sovereign-health.cmd` 核对 | health 可见有效阈 |
| 验收 | 同上 ask + **eval-all** | L7 诚实拒答；**L1～L6 仍 PASS** |

**注意**：阈调过头会导致正常 RAG 题失败 — **必须用 eval-all 回退**，不要只凭一条火星题。

**复原**：恢复 `rag.yaml` / 清环境变量 → health → **门禁 0**。

---

## 例 3 · SQL / 路由（库，不动权重）

| 项 | Deploy 动作 | 通过标准 |
|----|-------------|----------|
| 验收 | `ask "做一台 XF-120 材料费多少钱？"` | `[route: sql]`，含 **26.7** |
| 验收 | `python -m sovereign_ai.eval eval\fan_qa.example.jsonl` | **6/6** |
| 复合 | `ask "XF-120检验时材料费多少钱？"`（可选） | sql 路，**26.7** |

不涉及模型训练；BOM 未初始化时先 `bom-init.cmd`。

---

## 例 4 · 配置 / 换基座（整模或开关，不是 LoRA）

| 项 | Deploy 动作 | 通过标准 |
|----|-------------|----------|
| 手段 1 | 开 `sql_nl_format`（yaml 或 env），health + ask + **eval-all** | 现场口语可变好；**eval-all 仍 13/13**（eval 内强制关润色断言） |
| 手段 2（可选） | 换 `models.yaml` 的 `chat` tag，`health` **前后各存 JSON**，`eval-all` | 行为变但 **fan 数字不变** |

**不要**用本例验证 adapter；换 tag 是 **整包模型**，与 **D 层 LoRA** 不同（见 025 第一节）。

---

## 例 5 · 权重探针（可选，依赖你真训 adapter）

详见 [`P1-weight-rule-probe.md`](P1-weight-rule-probe.md)。Deploy 顺序：

1. **门禁 0**  
2. `copy data\samples\p1-synthetic-train-rule.md data\raw\` → `ingest.cmd` →  
   `p1-weight-rule-probe.ps1 -Phase with-doc`  
3. **训练**（逐步见 **`027-qlora-train-runbook.md`**；公众号 **027**）  
4. 删 raw 探针 md → `python -m sovereign_ai.ingest --prune` → `ingest-status.cmd` →  
   `p1-weight-rule-probe.ps1 -Phase after-base`  
5. `models.yaml` 指向 **具名 adapter 模型** →  
   `p1-weight-rule-probe.ps1 -Phase after-adapter` → **再跑门禁 0**

探针 eval **不进** `eval-all`；但 **门禁 0 必须始终 13/13**。

---

## 微调时的算力使用（Deploy 实操）

本仓库 **日常主权问答** 与 **QLoRA 训练** 是两类负载，宜分开规划。

### 推理侧（例 1～4、门禁 0、Ollama ask/embed）

| 组件 | 典型占用 | 说明 |
|------|----------|------|
| `chat` 7B q4_K_M | 约 **4～8 GB VRAM**（GPU）或 CPU 较慢 | Ollama 自动选 GPU；`eval-all` 连续 13 问会 **持续占用** 一段时间 |
| `embed`（ingest / RAG） | 低于 chat，但 ingest 批量大时 **CPU/GPU 会忙** | 与 chat 共用 Ollama 时注意排队 |
| Chroma / SQLite | 磁盘 + CPU | 一般不是瓶颈 |

**建议**：跑 **eval-all** 或对照实验时，关闭其它占 GPU 的大任务；笔记本上同时开游戏 + eval 容易超时失败。

### 训练侧（例 5 · QLoRA，在 Deploy 外或独占窗口）

| 项 | 建议 |
|----|------|
| **硬件** | **NVIDIA GPU** 常见起步 **8 GB+ VRAM**（7B QLoRA 小 rank、短序列）；更大 batch/长上下文要更多显存 |
| **与 Ollama 争用** | 训练框架（PyTorch / Unsloth 等）与 Ollama **同时占 VRAM** 易 OOM → 训练前 **停 Ollama 服务** 或换到 **另一台机器** 训完只拷 adapter |
| **CPU-only 训练** | 7B QLoRA **极慢**，仅适合极小实验；**不作为** 025 示范默认 |
| **时长** | 探针语料 `p1_synthetic_rule.train.example.jsonl` 仅 **数条**，训调通流程通常 **分钟级**；真实企业语料是 **另一量级** |
| **训后** | 合并/导出 adapter → Ollama **新 tag**（勿覆盖生产 tag）→ 仅 **阶段 C** 与 **门禁 0** 使用 GPU 推理验证 |

### 建议记录（写进 Deploy 记录或运维笔记）

- 训练：GPU 型号、峰值 **VRAM**（`nvidia-smi`）、步数、终 loss（可选）、语料条数  
- 推理：`health` 里 **chat/embed** tag；门禁 0 的 **13/13** 与训前对比  
- 若训后 **fan 价钱题** 失败 → **adapter 作废**，不要上线

### 与「主权」的关系

- **算力花在哪**应可交代：日常 **本机推理** 服务业务；**微调** 是低频、可计划的 **离线窗口**，不应默认同机 7×24 边训边答。  
- **eval-all** 是廉价回归；**真训练** 是贵操作 — 更要用 **024 决策树** 确认 **已经 A～C 用尽** 再做 D。

---

## 025 发文最低标准（编辑自检）

- [ ] 门禁 0 全绿 + Deploy 记录已填  
- [ ] 至少 **例 3**（fan eval）与 **例 1 或 2** 之一在 Deploy 实拍可复述  
- [ ] 正文未承诺「仓库一键训练」；若写例 5，注明 **训练框架与算力自备**  
- [x] 025 图/封面与 `wechat-ready-025` 已生成（**已发布** 2026-12-13）

例 5 与完整探针 **非** 发文硬性条件，除非你在正文声称「我们已在 Deploy 跑通探针」。