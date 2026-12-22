# 通用制造企业 Agent 平台 — 融合蓝图 v2

> **版本**：v2.2（§03 章节顺序；P0 多租户 ADR 会签与签字口径）  
> **适用**：多企业可配置、文档 + 结构化数据 + 嵌套流程、低代码 + AI、私有化/独立部署为主  
> **文档用途**：立项、架构评审、招标 NFR 附件、实施里程碑门禁

---

## 01 愿景与原则

### 1.1 定位

可配置的 **企业智能体操作系统**：统一接入文档、业务系统结构化数据、库表数据；支持嵌套流程与人机协同；业务侧低代码 + AI，IT 侧连接器与权限；**企业差异 = 配置包（Pack）**，不写死在平台核心代码。

### 1.2 四条原则

| # | 原则 | 含义 |
|---|------|------|
| 1 | **配置驱动** | Connection / Semantic / Workflow / Agent 四类 Pack + Golden Pack + Release Manifest |
| 2 | **单主干编排** | **Kestra** 为业务流程主干；Agent 以流程节点为主、对话直达为例外 |
| 3 | **效果可证 + 行为可追** | 黄金问题集（好不好）+ Trace/审计（谁做了什么） |
| 4 | **交付可复制** | 第二家企业边际交付成本显著低于第一家（向导、模板、GitOps、自动化） |

### 1.3 明确不做

- 不把 **n8n**（SUL）或 **Dify 社区版** 当作「多企业 OEM / 多 Workspace SaaS」免费内核（许可额外限制）。
- 不同时部署 **RAGFlow 全套检索栈** 与 **独立 Qdrant 管线**（见 §04）。
- 不让 **Workflow 与 Agent 并列指挥**运行时（见 §05）。

---

## 02 能力全景（含贯穿治理）

治理层 **贯穿** 所有请求与发布路径，而非与业务层并列堆砌。

```mermaid
flowchart TB
  subgraph cross [贯穿治理]
    RBAC[租户 / 组织 / RBAC / 数据权限与脱敏]
    Eval[黄金问题集与效果门禁]
    Rel[失败治理：幂等 / 重试 / 超时 / 补偿 / DLQ]
    Pub[变更影响分析 + 灰度 + 版本回滚]
    Obs[Trace / 审计 / 模型与 token 成本]
  end

  subgraph exp [体验层]
    Entry[统一入口 / 白标嵌入门户与 IM]
    Chat[对话 Copilot：问答 / 报告 / 办事意图识别]
    LC[低代码：Kestra No-Code + AI Copilot 建流程]
    Copilot[AI Copilot 生成 YAML 草稿]
    Mkt[模板市场：行业包 / 企业自建 / 上架]
    Copilot --> LC
  end

  subgraph brain [智能与流程层]
    WF[Kestra 主干：subflow / 审批链 / 集成 / 调度]
    AgentNode[Agent 节点：拟稿 / 分类 / 抽取 / 检索增强]
    ChatAgent[对话 Agent：纯探索问答例外路径]
    RAG[RAG 服务：单栈检索]
    Temporal[Temporal 例外域：强一致写回]
  end

  subgraph data [数据与交付层]
    Conn[连接器与 Tool 网关]
    Sem[语义层 / 本体映射]
    Store[文档库 + 单栈索引 + ACL]
    Deliv[租户开通与交付工具链 / 配置中心]
    API[开放 API 与开发者生态]
  end

  Entry --> RBAC
  Chat --> RBAC
  LC --> RBAC
  RBAC --> Chat
  RBAC --> WF
  RBAC --> ChatAgent

  Chat -->|办事类意图| WF
  Chat -->|纯问答| ChatAgent
  LC --> WF

  WF --> AgentNode
  WF --> Conn
  WF -->|强一致写回清单内| Temporal
  AgentNode --> RAG
  AgentNode --> Conn
  ChatAgent --> RAG
  ChatAgent --> Conn

  RAG --> Store
  Conn --> Sem
  Store --> Sem

  Deliv --> Mkt
  Deliv --> Sem
  API --> Conn

  WF --> Rel
  AgentNode --> Rel
  Conn --> Rel
  Rel --> Obs
  WF --> Obs
  Chat --> Obs
  Eval --> Pub
  Pub --> Deliv
```

### 2.1 能力清单与优先级

| 能力 | 层级 | 阶段 |
|------|------|------|
| 文档 / 结构化 / DB 数据接入 | 数据层 | P1–P2 |
| 嵌套流程、审批、人机协同 | Kestra 主干 | P1–P3 |
| 低代码 + **AI 辅助建流程**（Copilot） | 体验 + Kestra | P2–P3 |
| 租户、RBAC、数据权限脱敏 | 贯穿治理 | P1 起 |
| Trace / 审计 | 贯穿治理 | P1 起 |
| **黄金问题集**与发布门禁 | 贯穿治理 | P2 起 |
| **租户开通与交付工具链** | 数据/交付 | P2 起 |
| **白标与多入口** | 体验 | P3–P4 |
| **变更影响分析 + 灰度** | 贯穿治理 | P3 起 |
| **失败治理**（幂等/DLQ/执行树） | 贯穿治理 | P1 基础，P2 完整 |
| **开放 API 与生态** | 数据/交付 | P3–P4 |
| **Temporal 例外域** | 智能与流程 | P3 按需 |

---

## 03 技术架构与开源选型

### 3.1 编排决策（v2 核心变更）

| 角色 | 选型 | 许可证 | 说明 |
|------|------|--------|------|
| **主编排内核** | [Kestra](https://github.com/kestra-io/kestra) | **Apache-2.0**（core） | YAML + No-Code、subflow、AI Agent/RAG 任务、Copilot、Flow-as-MCP |
| **强一致写回（例外）** | [Temporal](https://github.com/temporalio/temporal) | **MIT** | 仅 **ECN 多系统协同、不可逆链式写回** 等清单内场景；由 Kestra 触发 Temporal workflow 或经 Tool 网关调用 |
| **探索型 Agent 图（可选）** | [Langflow](https://github.com/langflow-ai/langflow) | **MIT** | 复杂多 Agent 原型或非流程类实验；**非主干**，避免与 Kestra 双低代码 |
| **模型网关** | [LiteLLM](https://github.com/BerriAI/litellm) | **MIT** | 国产/私有化模型路由、配额、计量 |
| **身份 SSO** | [Keycloak](https://github.com/keycloak/keycloak) | **Apache-2.0** | OIDC；组织/岗位映射到平台 RBAC |
| **POC 一体（单企业、单 Workspace）** | Dify / Flowise | 见许可说明 | **仅验证场景价值**；P2 前迁至本蓝图栈 |

**Kestra 多租户**：OSS 单实例 + **自研平台壳**做租户隔离与策略；或采购 **Kestra Enterprise**（多租户、SSO、审计策略）。**必须在 P0 以 ADR 二选一**（见 §03.4、§09 P0 门禁）；未放行不得开工 P1。

**自研平台壳（不可外包给单一开源产品）**：配置中心、Pack 生命周期、Tool 权限代理、Human Task 门户、黄金集 CI、影响分析、灰度、白标嵌入 SDK。

### 3.2 许可证红线

| 项目 | 风险 | 策略 |
|------|------|------|
| n8n（SUL） | 嵌编辑器给客户配流程 ≈ OEM | 不作为平台内核；客户 **自用** 自动化可另议 |
| Dify（改 Apache-2.0） | 多 Workspace 多租户、去前端 Logo 需授权 | 不做 SaaS 内核；单厂 POC 可用 |
| AGPL/GPL 低代码 | 闭源产品嵌入 | 不纳入依赖 |
| Airbyte（ELv2） | 商用条款 | 连接器量大时再评；短期自研只读 API + JDBC |

### 3.3 基础设施与 LLM 层（成本项）

| 组件 | 用途 | 备注 |
|------|------|------|
| **PostgreSQL** | 平台元数据、Kestra 后端、Keycloak | 必选 |
| **对象存储**（MinIO/S3） | 文档原件、Pack 制品 | 必选 |
| **Redis**（或等价） | 缓存、限流、会话 | 视部署架构 |
| **消息/事件**（Kafka/NATS，可选） | MES/ERP 事件触发 Kestra | P3+ |
| **检索后端（二选一）** | 见 §04 | 与 RAG 路径绑定 |
| **GPU/CPU 推理** | 私有化 LLM 或 API 调用 | LiteLLM 后端的节点规格 |

**LLM 策略**：租户级模型白名单；敏感域 **数据不出厂**；Obs 记录 token 与模型版本；黄金集回归绑定模型/Prompt 变更。

### 3.4 架构决策与责任（ADR）

小团队不设「架构委员会」；下列角色与流程 **替代原设计中对「架构委员会」的依赖**（§05、附录 A 均引用本节）。

| 角色 | 职责 |
|------|------|
| **平台架构负责人**（通常 1 人，可兼技术负责人） | 维护本蓝图；起草/合并 **ADR**；对 Kestra 多租户选型、Temporal 是否引入等做 **最终技术裁决** |
| **产品 / 交付负责人** | 会签交付形态与 **成本模型**（如 Kestra EE 授权 vs 自研壳人月）；会签业务必要性（如是否值得为某场景引入 Temporal） |
| **开发负责人** | 会签 **工作量与排期**（含 P1 租户隔离、POC 迁移人月） |

**ADR 约定**：`docs/adr/NNN-<slug>.md`，包含背景、选项、决定、后果；经 PR 评审合并后生效。

**《Kestra 多租户策略 ADR》（P0 必选）**：

1. **起草**：平台架构负责人（OSS+自研壳 *或* Kestra EE，含 3 年成本粗算与技术方案）。  
2. **会签**：**产品/交付负责人**（成本与交付形态）+ **开发负责人**（P1–P2 工作量）在 ADR 上签字或 PR 批准。  
3. **放行**：**P0 评审** — 三方负责人（或授权代表）共同签字；**ADR 已合并入仓库**；未满足则 **禁止开工 P1**（与 §09 P0 门禁一致）。

**《强一致写回场景清单》（附录 A）变更权限**：

1. **提议**：平台架构负责人或开发负责人（须附业务说明、失败模式、Kestra 单独能否满足）。  
2. **批准**：对应 **ADR 通过** + 产品/交付负责人会签 + 平台架构负责人签字。  
3. **禁止**：未经 ADR 在项目中新增 Temporal 依赖或扩大清单外写回范围。

---

## 04 RAG 单栈决策（评审必答）

**禁止** RAGFlow + 独立 Qdrant 双栈并行。

| 路径 | 组成 | 何时选 |
|------|------|--------|
| **A. RAGFlow 全套** | RAGFlow + **Elasticsearch 或 Infinity**（DocEngine） | 要快上线文档 RAG；接受 ES/Infinity 运维；平台经 **API + ACL 代理** 访问 |
| **B. 自研 pipeline** | 解析服务 + 分块 + **Qdrant** + 自研 hybrid/BM25（按需） | 要强控、依赖极简、工程团队愿维护检索 |

**P0 结束前** 选定 A 或 B；**P1 只部署所选栈**；黄金集、权限、评测只绑一条链路。切换栈 = 重新索引 + 全量黄金集回归。

---

## 05 运行时规则（主从关系，不可含糊）

### 5.1 默认路径

```
用户 @ 任意入口 → RBAC 策略
  → 办事类 / 需留痕 / 需审批 → Kestra Flow（execution_id）
       → 自动化任务节点 | AI Agent 节点 | Human Task 节点 | 调用 Temporal（例外）
  → 纯探索问答、无业务流程挂载 → 对话 Agent（仍经 RBAC、Tool 网关、Store ACL）
```

### 5.2 约束

1. **Kestra Flow 是主干**：嵌套 subflow、调度、补偿、重试、审计挂载点均以 `execution_id` / `trace_id` 为准。  
2. **Agent 首选形态**：Flow 内 **AI 任务节点**（拟稿、分类、抽取、带引用的问答）。  
3. **对话 Agent**：不替代主干；办事意图 **必须路由到 Flow**（可自动实例化模板 Flow）。  
4. **写操作**：一律经 Tool 网关（幂等键、超时、审计）；禁止 LLM 直连生产库。  
5. **Temporal**：仅 **《强一致写回场景清单》** 内；清单变更按 **§03.4 ADR 流程**（初版建议：ECN 跨 ERP/MES/PLM 一致发布）。

### 5.3 AI 辅助建流程

- Kestra **Copilot** / MCP `author_flow` 生成 **YAML 草稿** → 人工/IT 修订 → 测试环境 → 黄金集门禁 → 灰度 → 生产。  
- 生成物 **100% 为平台标准 Pack**，可 GitOps、可 diff。

---

## 06 配置包模型

| Pack | 内容 |
|------|------|
| **Connection Pack** | 数据源、API、凭据模板（密钥不进 Git） |
| **Semantic Pack** | 实体、字段、同义词、NL2SQL/工具参数映射（**影响分析**核心对象） |
| **Workflow Pack** | Kestra flow YAML、表单、审批矩阵、subflow 引用 |
| **Agent Pack** | 系统提示、工具白名单、节点级 RAG 配置 |
| **Golden Pack** | 黄金问题、期望引用、容差、负例 |
| **Release Manifest** | 版本、灰度范围、依赖 Pack 版本、回滚指针 |

**交付工具链**：初始化向导 → 选行业模板 → 导入 Pack → 冒烟（内置 Golden 子集）→ dev → staging → prod。

---

## 07 非功能需求与验收标准（摘要）

详细阈值可在招标时改为 SLA；逻辑不变。

### 7.1 AI 辅助建流程

- ≥70% 标准业务描述（20 条语料）修订 ≤30 分钟后测试环境可跑通。  
- 生成物 100% 可导入配置中心。  
- 同类场景 IT 配置工时较纯手动画布下降 ≥40%（5+5 场景对比）。

### 7.2 黄金问题集

- 每上线场景 Pack ≥30 条（含负例），带引用/数值标注。  
- 生产发布前：引用正确率 ≥90%，任务成功率 ≥85%（未达标禁止全量）。  
- 映射/Prompt/模型/分块变更后 24h 内全量跑批 + diff 报告。

### 7.3 租户开通与交付

- Pack 就绪前提下，新租户至测试环境可演示 ≤4 人时。  
- 第二家同类企业交付人天 ≤ 首家 50%。  
- Pack 导出导入结构一致性 100%。

### 7.4 白标与多入口

- ≥3 种入口（Web 嵌入、IM 机器人、REST/Webhook）+ 集成文档。  
- 租户级 Logo/主色/产品名；全入口 audit 关联同一 `trace_id` 100%。

### 7.5 变更影响分析 + 灰度

- 修改 Semantic 项后 &lt;1min 列出依赖工具/flow/租户（抽查一致率 ≥95%）。  
- ≥2 级灰度；配置回滚 ≤15min；回滚后黄金集不低于回滚前。

### 7.6 失败治理

- 写操作节点 3 次重试无重复单（幂等）。  
- 无无限挂起实例（7 天巡检）。  
- 失败实例 ≤5min 在执行树定位（Flow + Agent 工具 + Temporal 子 span）。

### 7.7 开放 API 与生态

- 第三方 Tool 不经改核心即可在沙箱租户注册并调用。  
- 未上架 Tool 生产不可引用。  
- 标杆项目 ≥30% 连接器由客户/SI 实现。

---

## 08 标杆场景（制造业）

| 场景 | 主干 | Agent 节点 | 备注 |
|------|------|------------|------|
| 来料检验 / 8D | Kestra subflow + Human Task | 拟稿 8D、相似案例检索 | 黄金集偏引用 |
| 设备故障问答 + 派单 | Flow 派单 + 审批 | RAG SOP + 备件 Structured 查询 | Tool 网关只读 MES |
| ECN / 变更影响 | Kestra + **Temporal**（若跨系统写回） | 影响分析报告草稿 | 强一致写回走例外清单 |
| 管理/质量 Copilot 报告 | Flow 取数 + 生成 | 自然语言报告、图表说明 | 办事进 Flow |

---

## 09 实施路线图（周期 + 门禁）

**参考团队**：平台 6–10 人（含 1 架构、2 后端、1 前端、1 实施、1 QA）。周期可 ±30% 调整。

| 阶段 | 周期 | 目标 | 交付 | 门禁 |
|------|------|------|------|------|
| **P0** | 2–3 周 | 边界与选型 | 许可矩阵；**《Kestra 多租户策略 ADR》**（按 §03.4 起草与会签）；**Kestra/Temporal 边界清单**；**RAG A/B 决策**；3 标杆场景；交付形态（独立部署/SaaS）；指定三名负责人 | 法务签依赖；**多租户 ADR 已合并 + 产品/交付与开发会签 + P0 评审三方签字**（§03.4）；**未通过则禁止开工 P1** |
| **P1** | 4–6 周 | 可演示 E2E | 按 P0 ADR 落地租户隔离；Keycloak；Kestra ≥2 flow（含 subflow）；RAG **单栈**；Trace；写操作幂等/超时/重试；Pack 导入导出 | 角色不同数据范围；幂等演练通过 |
| **P2** | 4–6 周（**若做过 POC，建议 6–8 周**） | 首家付费可上线 | ≥2 连接器；Semantic v1；Tool 网关；黄金集 v1；开通向导；Human Task v1；执行树 + DLQ；**POC 场景迁移至 Kestra Workflow/Agent Pack**（若 §9.1 已做 POC） | 黄金集门禁达标；开通 ≤4 人时；**POC 迁移项已验收或明确无 POC** |
| **P3** | 6–8 周 | 第二家复制 | Copilot 改 flow 生产；影响分析 + 灰度；模板市场；**Temporal 试点（若 ECN 在范围）** | 第二家人天 ≤50%；灰度回滚演练 |
| **P4** | 持续 | 规模化 | 白标多入口；开放 API 上架；行业 Pack；评测 CI 常态化 | 生态连接器占比指标 |

### 9.1 POC 捷径（可选）

单企业 **4–8 周** 内可用 Dify/Flowise 验证「员工是否买单」；**不视为 v2 架构**；正式栈迁移纳入 **P2 显式交付**，不得隐含在 P1。

**迁移现实**：Dify/Flowise 上的流程 **不会自动变成 Kestra YAML**，须 **人工重写**（可用 Kestra Copilot 加速），并重绑连接器、权限与黄金集。

| 项 | 规划假设 |
|----|----------|
| 工时 | **约 0.5–1.5 人月 / 场景**（视集成与审批复杂度） |
| 产出 | 对应 **Workflow Pack + Agent Pack + Golden 子集** 进入配置中心 |
| 排期 | 做过 POC 时 **P2 周期按 6–8 周** 预算；POC 场景数 &gt;2 时顺延或砍 scope |

P2 结束前：POC 验证过的标杆场景在 Kestra 上 **可生产试运行**（或 PM 书面确认本期不做 POC）。

---

## 10 风险登记

| 风险 | 缓解 |
|------|------|
| Kestra Human Task 体验不足 | 自研待办门户 + Kestra 信号/暂停模型；清单写入 P1 |
| Kestra OSS 多租户弱 | 平台壳隔离 namespace + 策略；或 Kestra EE |
| Copilot 生成 flow 质量不稳 | 黄金集 + 强制人工审批；仅发布修订后 YAML |
| RAG 换栈成本高 | P0 一次选对；变更走 Release Manifest |
| Temporal 范围蔓延 | §03.4 ADR + 附录 A 变更权限；清单外禁止引入 Temporal |
| 实施仍人月线性 | Pack 成熟度与 Copilot 指标纳入 PMO 考核 |

---

## 11 文档索引（单库维护）

| 章节 | 内容 |
|------|------|
| 本文 §01–02 | 愿景、能力全景 |
| §03–04 | 技术选型、ADR 责任、RAG 决策 |
| §05–06 | 运行时、Pack |
| §07 | NFR 与验收 |
| §08–10 | 场景、路线图、风险 |

**变更记录**

| 版本 | 日期 | 说明 |
|------|------|------|
| v1 | — | 初版：Temporal 主干 + RAGFlow/Qdrant 未定 + 双编排含糊 |
| v2 | 2026-12-22 | Kestra 主干；RAG 单栈；主从 runtime；贯穿治理图；P0–P4 周期与 infra/LLM |
| v2.1 | 2026-12-22 | P0 Kestra 多租户 ADR 门禁；§03.4 ADR 与责任人；POC→Kestra 迁移工时；Mermaid Copilot 归入体验层 |
| v2.2 | 2026-12-22 | §03.3/§03.4 顺序修正；多租户 ADR 会签与 P0 三方签字口径 |

---

## 附录 A：强一致写回场景清单（初稿，需 ADR 确认）

1. ECN 批准后同步 ERP/MES/PLM 且要求跨系统原子性或可补偿 saga。  
2. （待定）库存锁定与生产订单释放链。  
3. 新增条目须按 **§03.4**：**业务说明 + 失败模式 + Kestra 单独是否不足** → ADR → 产品/交付会签 → 平台架构负责人批准后加入清单并部署 Temporal。

## 附录 B：与 Langflow / Dify 的边界

| 产品 | 在 v2 中的位置 |
|------|----------------|
| Langflow | 可选：复杂 Agent 实验室；生产默认 Kestra AI 任务 |
| Dify | POC only；不进入多租户产品内核 |
| Flowise | 同 Dify，更轻量 POC |

## 附录 C：术语

| 术语 | 定义 |
|------|------|
| Pack | 可版本化、可导入导出的配置制品 |
| 主干 Flow | Kestra execution，承载办事与审计主键 |
| 贯穿治理 | 每条请求与每次发布必经的策略与闸门 |
| 单栈 RAG | RAGFlow 路径 A **或** Qdrant 自研路径 B，不并存 |