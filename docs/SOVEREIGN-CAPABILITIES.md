# 主权 AI · 技术要点（实践清单 + 后续规划）

**原则**（见 `docs/journal/SERIES-EDITORIAL.md`）：

- 练 **本事**：数据/规矩谁说了算、本机可验、可审计、不瞎编。
- **14 起**：每项能力实践 **一篇公众号**（见 `docs/journal/SERIES-ARTICLE-MAP.md`）。
- **不** 按路由分支堆文（clarify/compound 等不单开新篇）。
- **已发 07–13 不返工**；新工作只补「尚未实践」项。

---

## 一、已实践（代码 + 可跟做）

| ID | 要点 | 能力含义 | 主要落点 | 验收 |
|----|------|----------|----------|------|
| S1 | 算数只信库 | BOM 不经云端估 | `bom/queries`, template | fan eval / 26.7 |
| S2 | 规矩只信语料 | RAG + 引用 | ingest, citations | eval 7 题 |
| S3 | 一口径一问 | 单 `ask` | `ask_question` | eval-all |
| S4 | 本机可回归 | 行为可重复 | `expected_route` 等 | 13/13 |
| S5 | 私有数据不进 Git | 数据主权边界 | gitignore, private | 操作纪律 |
| S6 | 私有 BOM 灌库 | 你先导入再问答 | `bom-import-private` | fan eval |
| S7 | 外部 BOM 只读指读 | 数在盘上也只读 SQL | `SOVEREIGN_BOM_DB` | external-bom-eval |
| S8 | 双意图不瞎猜 | 人可选路 / 复合 | clarify, compound | clarify/compound eval |
| S9 | SQL 展示不篡改口径 | 润色不改 data | `sql_nl_format` | compare / eval 强制模板 |
| S10 | 语料与索引一致 | 删稿不悬空 | `ingest --prune` | 手测删 md 再 prune |
| S11 | 本机问答留痕 | 审计 route，不存答案 | `SOVEREIGN_ASK_AUDIT` | jsonl + health |
| S12 | 推理边界可见 | Ollama 地址/模型可核对 | `ollama_boundary`, `/health` | boundary-check + health |
| S12b | 可选仅环回 Ollama | 非 loopback 配置先行拦截 | `SOVEREIGN_OLLAMA_LOCAL_ONLY` | pytest misconfig |
| S13 | ingest 清单可核对 | 何时哪些 md 进索引 | `ingest_manifest.json`, `--status` | status + health |
| S14 | 检索诚实拒答 | 离题不调 chat | `SOVEREIGN_RAG_MAX_DISTANCE` | rag-honesty-eval |
| S15 | 栈一键体检 | 问前知缺哪环 | `sovereign_ai.preflight` | preflight 无 FAIL |

**公众号**：07–19 已发（[AI-18](https://mp.weixin.qq.com/s/2kiGwSGdChyBAgTCgjZPvg) · C1，[AI-19](https://mp.weixin.qq.com/s/qpXLa-GIclK-VA64gkEDlg) · C2）。S8 路由细节不单篇；AUTO compound 见 `014-supplement-auto-compound.txt`。

---

## 二、后续要实践的技术要点（请你过目）

每项含：**练什么**、**建议实现**、**怎么算练成**、**是否值得单独成篇**。

### 波次 A — 收口 Phase 2「本机可管」（建议先做）

| ID | 要点 | 练什么（主权含义） | 建议实现 | 练成标准 | 公众号 |
|----|------|-------------------|----------|----------|--------|
| **A1** | **14 外部 BOM 定稿** | 数从哪来：灌库 vs 指外链 | 已有 S7；补 runbook 一段 | Deploy：build-external + eval + 14 正文 | **是（14 主文）** |
| **A2** | **推理边界可见** | 推理也留在本机、可核对 | S12/S12b；AI-15 已发 | health + boundary-check | **已发（15）** |
| **A3** | **ingest 清单（manifest）** | 哪些 md 何时进索引可核对 | S13；AI-16 已发 | touch md → stale；re-ingest 更新 | **已发（16）** |
| **A4** | **检索诚实拒答** | 规矩不够就明说，不编造 | S14；`rag_honesty.example.jsonl` | probe + 2/2 honesty | **AI-17 已实践** |

### 波次 B — 数据接入仍只读（H 柱，不接实时 ERP）

| ID | 要点 | 练什么 | 建议实现 | 练成标准 | 公众号 |
|----|------|--------|----------|----------|--------|
| **B1** | **HTTP 拉 BOM 快照** | 数在 URL/共享盘，仍不进 Git | `scripts/fetch-bom-snapshot.ps1` → `storage/incoming/fan_bom.db` + `SOVEREIGN_BOM_DB` | 模拟 file:// 或内网静态 URL；eval 可选手测 | **15 能力篇主块** |
| **B2** | **快照新鲜度** | 用的哪天的数，一眼可知 | manifest 记 `fetched_at`、`sha256`；SQL 答案或 health 显示 | 换快照后合计变且 manifest 变 | 与 B1 同篇 |
| **B3** | **多快照切换（非多路由）** | A/B 库对比仍本机 | 两个 env 路径 + 文档；或 `bom-compare` 已有思路扩展 | 手测两路径问同一句 | 可选短文 |

### 波次 C — 运维与可信（偏 Deploy，少炫技）

| ID | 要点 | 练什么 | 建议实现 | 练成标准 | 公众号 |
|----|------|--------|----------|----------|--------|
| **C1** | **问答留痕（S11）** | 问后记 route/ok，不存 answer | `SOVEREIGN_ASK_AUDIT`, `ask.jsonl`, health | Deploy 实拍 + jsonl | **AI-18 已实践** |
| **C1+** | **审计加深** | 谁、何时、cli/serve 来源 | audit 加 `source`、可选用户 id | 合规演示 jsonl | 未来附录 |
| **C2** | **一键体检** | 本机栈是否就绪 | `sovereign_ai.preflight` · `sovereign-preflight.cmd` | Deploy 一条命令无 FAIL | **AI-19 已实践** |
| **C3** | **配置即边界** | 模型/集合从哪读一目了然 | `health_snapshot` · `docs/config/README.md` · `sovereign-health.cmd` | CLI 与 `/health` 一致 | **AI-20 已实践** |

### 明确暂不实践（写在边界里即可）

| 项 | 原因 |
|----|------|
| ODBC / 实时 ERP 双向同步 | 超 Phase 2；替换 COOP/Jenkins 库 |
| 云端 LLM 算 BOM | 与 S1 矛盾 |
| `0.0.0.0` 暴露 + 登录 | 06/11 已划界 |
| 每路由一档 env 百科 | 违背 SERIES-EDITORIAL |
| 通用 NLU 拆句 | 无本地 eval 把握不做 |

---

## 三、实施顺序（已定：逐项实践 + 逐项发文）

见 **`docs/journal/SERIES-ARTICLE-MAP.md`**。

```text
主连载：**AI-01～AI-21 已发**（AI-21 系列小结，涵盖 01～20）；此后 **专题** 按需（B1+B2、微调等见 `SERIES-ARTICLE-MAP.md` §二）
补充（Phase 3+）：微调/QLoRA、推理迁移、多语言等 — 见 SERIES-ARTICLE-MAP §二  

**P1-D 探针（规划中 · 仓库已有 eval）**：训虚构规矩 → 删 `data/raw` 文档 → 对比基座 vs adapter — `docs/journal/P1-weight-rule-probe.md`
```

**当前**：**主连载已收口**。**AI-21 系列小结**（2026-12-07）https://mp.weixin.qq.com/s/fwIRj7ZufVumkBIMZrcK-Q ；后续 **专题** 不定连载，遇题再实践发文。

---

## 四、与 Phase 2 支柱对照

| 柱 | 已实践 | 规划中 |
|----|--------|--------|
| A SQL | S1,S6,S7 | B1,B2 |
| B 路由 | S3,S8（不单篇） | — |
| C ingest | S5,S6,S10 | A3,B1 |
| D NL 展示 | S9 | — |
| E 回归 | S4 | A4 eval |
| F UI | serve, intent | A2 health |
| G 多型号 | eval XF-200 | 随 schema |
| H 连接器 | S7 POC | B1,B2 |
| I 复合/澄清 | S8 POC | AUTO 仅补充 |

---

## 五、文件维护

- 做完一项：**ID 挪到第一节**，注明 commit / eval。
- 你调整优先级：直接改 **第二节表格** 或在本节留言。
- 公众号只从 **「是否成篇」列** 挑主文，其余进 runbook / 能力合并稿。

---

## 附录：当前仓库入口

| 文档 | 用途 |
|------|------|
| `docs/journal/SERIES-EDITORIAL.md` | 写什么 / 不写什么 |
| `docs/PHASE2-ROADMAP.md` | 柱 A–I |
| `docs/runbook.md` | Deploy 跟做 |
| `docs/journal/014-formal-corpus.md` | 14 主文（S7） |