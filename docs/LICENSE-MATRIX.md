# 许可矩阵（P0 交付物）

> **版本**：v1（2026-12-22 初稿，待法务签字）  
> **用途**：蓝图 §09 P0 门禁第一项交付物；支撑 §03.2 许可证红线与法务签依赖。  
> **关联**：蓝图 §01.3、§03.1、§03.2、§03.3、§09；ADR-001（Kestra 多租户）、ADR-002（RAG 单栈）。  
> **状态**：待法务逐条核对目标 tag 的 LICENSE 原文并签字；未签字不得放行 P0。

---

## 1. 判定口径

1. **以目标 tag 为准，不以 README 或当前 main 分支为准**。同一项目不同版本许可可能改变（Redis、Elasticsearch 均已改过）。
2. **区分三种交付场景**，同一组件在不同场景下结论可能不同：
   - **内部研发/自用**：通常宽松；
   - **私有化交付（随产品分发二进制/镜像到客户环境）**：可能触发 AGPL/GPL 的源码提供义务；
   - **多租户 SaaS / 对外托管服务**：ELv2、SSPL、RSALv2、SUL 的核心限制区。
3. **源码许可 ≠ 官方构建许可**：Elasticsearch 官方构建默认 ELv2，源码可选 SSPL/ELv2/AGPLv3（8.16.0+）。
4. **多许可择一须记录选择**：如 Redis 8 的 RSALv2 / SSPLv1 / AGPLv3，选择结果写入本矩阵并由法务确认。
5. **所有条目的「版本/tag」列须在 P0 前填实**；留空视为未完成。

## 2. 主矩阵

| 组件 | 许可证（核实口径） | 私有化分发 | SaaS / 托管 | 在平台中的角色与处置 |
|------|-------------------|-----------|-------------|---------------------|
| Kestra OSS | Apache-2.0（core） | 允许 | 允许 | 主编排内核；核对 EE 功能是否位于独立目录 |
| Kestra Enterprise | 商业许可（待询价） | 按合同 | 按合同 | ADR-001 待决选项；报价与条款书面化 |
| Temporal | MIT | 允许 | 允许 | 例外域，ADR-003 准入清单内才用 |
| Langflow | MIT | 允许 | 允许 | 可选 Agent 实验室；核对企业版组件边界 |
| LiteLLM | MIT | 允许 | 允许 | 模型网关 |
| Keycloak | Apache-2.0 | 允许 | 允许 | SSO / 组织岗位映射 |
| RAGFlow | Apache-2.0 | 允许 | 允许 | ADR-002 路径 A 全套 |
| Infinity（InfiniFlow） | Apache-2.0 | 允许 | 允许 | 路径 A 检索后端；见 §3.4 的 ARM 注意 |
| Qdrant | Apache-2.0 | 允许 | 允许 | ADR-002 路径 B 向量库；待逐字核对目标 tag |
| Elasticsearch | 官方构建 ELv2；源码 8.16+ 可选 SSPL-1.0 / ELv2 / AGPLv3 | 允许（保留声明） | **受限**：ELv2 禁止将实质功能作为托管服务提供第三方；SSPL 要求公开服务栈源码 | **SaaS 形态下优先选 Infinity**；见 §3.1 |
| PostgreSQL | PostgreSQL License（BSD 类） | 允许 | 允许 | 平台元数据 / Kestra 后端 / Keycloak |
| MinIO | **AGPLv3**（2021-04-19 起） | **⚠ 分发触发开源义务** | AGPL 网络条款适用 | 与蓝图 §03.2「AGPL/GPL 不纳入依赖」冲突；见 §3.2 |
| Redis | 7.2 及之前 BSD-3-Clause；7.4 起 RSALv2+SSPLv1；8.0 起 RSALv2/SSPLv1/AGPLv3 三选一 | 7.2 允许；新版需按选择核对 | **受限**：RSALv2/SSPL 禁止托管服务；AGPLv3 需公开修改 | 锁定 7.2 或改用 Valkey（BSD-3-Clause）；见 §3.3 |
| Valkey | BSD-3-Clause | 允许 | 允许 | Redis 替代候选（缓存/限流/会话） |
| Kafka / NATS | Apache-2.0 | 允许 | 允许 | P3+ 事件触发（可选） |
| Dify | 修改版 Apache-2.0（附加条款：多租户 SaaS、去 Logo 需授权） | 受限 | **禁止**作为多租户内核 | **仅 POC**（附录 B）；P2 前迁出 |
| Flowise | Apache-2.0 | 允许 | 允许 | 仅 POC；不进产品内核（架构决策，非许可限制） |
| n8n | Sustainable Use License（非 OSI 开源） | 按条款 | **受限** | 不作为平台内核（§03.2）；客户自用另议 |
| Airbyte | ELv2 | 允许 | 受限 | 连接器量大时再评；短期自研只读 API + JDBC |
| Camunda | Camunda License v1（非纯开源） | 按合同 | 按合同 | 不纳入（Temporal 已覆盖例外域） |
| ToolJet / Windmill | AGPLv3 | ⚠ 分发触发义务 | AGPL 网络条款适用 | 不纳入依赖（§03.2） |
| MaxKB | GPLv3 | ⚠ 分发触发义务 | — | 不纳入 |
| FastGPT | 修改版 Apache-2.0（附加条款） | 受限 | 受限 | 不纳入 |

## 3. 本次核实新增的三处红线预警

### 3.1 Elasticsearch 的托管限制直接影响 SaaS 形态

ELv2 禁止"将软件实质功能集作为托管/管理服务提供给第三方"。SaaS 中放一个搜索框、或内嵌只读 Kibana 仪表盘通常允许；但**让租户直接访问大量 ES API / Kibana 能力则可能不被允许**。此外，「SSO、字段级/文档级安全、审计日志、向量检索增强」等能力位于 Platinum / Enterprise 付费层——**若平台依赖这些做租户级数据权限（§7.4），需计入授权成本或改用 Infinity**。

**处置**：P0 明确是否规划 SaaS 形态（§09 P0 交付物之一）。若规划，路径 A 的检索后端默认选 **Infinity（Apache-2.0）**，不选 ES；若选 ES，须法务书面确认边界并预算授权。

### 3.2 MinIO 与蓝图 §03.2 存在内部矛盾

蓝图 §03.3 将 MinIO 列为"对象存储（MinIO/S3）必选"，但 §03.2 写"AGPL/GPL 低代码不纳入依赖"。MinIO 自 2021-04-19 起为 **AGPLv3**，私有化交付若随产品分发其二进制/镜像，可能触发源码提供义务；网络交互场景还需考虑 AGPL 第 13 条。

**处置**：二选一——①改用 Apache-2.0 的 S3 兼容存储（如 SeaweedFS，目标版本待核对）；②保留 MinIO 但明确"由客户自行安装、平台不随包分发"，并由法务确认该交付形态不触发义务。**此决策需在 P0 与前一条一并定死**，否则 P1 部署方式无法确定。

### 3.3 Redis 版本许可已变，须锁定版本

Redis 7.2 及之前为 BSD-3-Clause；7.4 起取消 BSD 选项，改为 RSALv2 + SSPLv1 双许可；8.0 起加入 AGPLv3 成为三选一。RSALv2 与 SSPLv1 均禁止将软件作为托管服务提供第三方。

**处置**：P0 在「锁 Redis 7.2」与「换 Valkey（BSD-3-Clause）」之间定一个，写入部署基线；禁止部署时拉取 latest。

### 3.4 Infinity 的信创适配待实测

Infinity 为 Apache-2.0、单二进制、无外部依赖，许可证干净；但其官方文档列出的系统要求为 **x86_64 + AVX2**，虽有 arm64 构建产物，ARM 环境支持需实测确认。蓝图 §10 将信创适配列为早期需验证项——**若目标客户有 ARM/信创硬指标，此项与 ADR-002 路径 A 绑定，须在 P0 前用目标硬件验证**。

## 4. 已排除清单（黑名单）

| 组件 | 排除理由 |
|------|----------|
| n8n（SUL） | 嵌编辑器给客户配流程 ≈ OEM；客户自用另议 |
| Dify 社区版 | 多 Workspace 多租户、去 Logo 需授权；仅单厂 POC |
| ToolJet / Windmill（AGPLv3） | 闭源产品分发义务重 |
| Camunda（Camunda License v1） | 非纯开源；Temporal 已覆盖例外域 |
| MaxKB（GPLv3） | 分发义务 |
| FastGPT（改 Apache + 附加条款） | 商用限制 |

## 5. P0 待办与签字

- [ ] 逐条填入**目标 tag / 版本号**（当前全部待填）。
- [ ] 法务核对每项 LICENSE 原文，重点：ES 官方构建许可、Redis 目标版本、MinIO 交付形态、Kestra EE 商务条款。
- [ ] 定死 §3.1（SaaS 形态与 ES/Infinity）、§3.2（MinIO 替代或交付形态）、§3.3（Redis 版本或 Valkey）。
- [ ] 与 ADR-001（多租户）、ADR-002（RAG 单栈）的决策口径交叉核对，无冲突。
- [ ] 签字：平台架构负责人 ____ / 产品·交付负责人 ____ / 开发负责人 ____ / 法务 ____ / 日期 ____

> 核实来源：Elastic 许可与定价说明（2026-10 核验）、Redis/Valkey 许可对比（2026-12-19 核验）、InfiniFlow 官方仓库（2026-12 核验，RAGFlow 与 Infinity 均 Apache-2.0）。外部资料仅作线索，**最终以法务核对目标版本 LICENSE 原文为准**。
