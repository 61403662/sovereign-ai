# 主权 AI 公众号 · 能力实践 ↔ 篇序（14 起）

**约定**（2025-11 定）：**每实践一个技术要点（A/B/C 表中的一行）= 一篇公众号**（系列小结除外）。  
**主连载已收口**：AI-01～AI-21 已发（**AI-21** 为系列小结，涵盖 01～20）。**BOM 快照（B1+B2）** 等走 §二 专题，不单列主篇。

---

## 一、主系列顺序（Phase 2 收口）

| 序 | 篇 | 实践 ID | 拟标题 | 状态 |
|----|-----|---------|--------|------|
| 1 | **AI-14** | A1 | 接入外部 DB | **已发布** |
| 2 | **AI-15** | A2 | 问答连的是哪台 Ollama | **已发布** |
| 3 | **AI-16** | A3 | 哪些 md 进了向量库 | **已发布** |
| 4 | **AI-17** | A4 | 检索不够就拒答 | **已发布** https://mp.weixin.qq.com/s/NViQfgujtUiMtEofBsQjqg |
| 5 | **AI-18** | C1 | 问答留痕：记路不记答 | **已发布** https://mp.weixin.qq.com/s/2kiGwSGdChyBAgTCgjZPvg |
| 6 | **AI-19** | C2 | 本机一键体检 preflight | **已发布** https://mp.weixin.qq.com/s/qpXLa-GIclK-VA64gkEDlg |
| 7 | **AI-20** | C3 | 配置即边界——health 看见什么 | **已发布** https://mp.weixin.qq.com/s/S-NRwJ2TMHO7PUaja2Lq_w |
| 8 | **AI-21** | — | **主权 AI 系列小结**（**01–20** 总地图 + Deploy 习惯） | **已发布** https://mp.weixin.qq.com/s/fwIRj7ZufVumkBIMZrcK-Q |
| — | （跳过主篇） | B1+B2 | BOM 快照 + 新鲜度 | 并入 **§二 P5** 或以后补充；14 已覆盖只读指库 |

**流程（每篇固定）**

1. 实现 + eval / runbook  
2. Deploy 验收  
3. `0xx-wechat-body.txt` + 制作清单  
4. 发表后更新 `SOVEREIGN-CAPABILITIES.md`  

**不单列成篇**

- `SOVEREIGN_AUTO_COMPOUND` → `014-supplement-auto-compound.txt`  
- clarify/compound → 12/13  
- **C1+** audit 加深（cli/serve、用户 id）→ 附录或半页  

**编辑原则**：`SERIES-EDITORIAL.md`（写 **本事**，不写路由大全）。

---

## 二、补充实践（Phase 3+，不占主系列编号）

主系列收尾后，按需发 **补充篇**（仍强调 **本机 + eval**）：

| 选题 ID | 练什么 | 与主权关系 | 建议形式 |
|---------|--------|------------|----------|
| **P1** | 微调 / QLoRA / PEFT | 改权重 vs 改索引；价钱仍只信库 | **024–026** 边界 + eval 门禁；**027–031** 本机 QLoRA 结果、训练实操与复盘 |
| **P2** | 模型版本与升级回归 | `models.yaml` 变更怎么不翻车 | 补充篇，挂 15 |
| **P3** | Ollama → vLLM（或同类） | 只换推理 `base_url`，业务不动 | 运维补充 |
| **P4** | 多语言 / 领域语料 | 换 ingest 后重 probe、重阈 | 案例文，挂 16–17 |
| **P5** | B3 多快照对比 | 两路径问同一句 | runbook 或短文 |
| **P6** | ODBC / 企业连接器 | 仍只读 | 能力表「暂不」；真做再评估 |

### 专题发表状态（不占 AI-22+ 主编号）

| 稿 | 标题 | 链接 |
|----|------|------|
| **022** | 开放权重与本机 AI - 从产业链看「黄仁勋国会听证」 | **已发布** https://mp.weixin.qq.com/s/hpya8vfnZUDteoMTUwwFig |
| **023** | 你更愿意生活在哪种未来？ | **已发布** https://mp.weixin.qq.com/s/3VfO2qXC-S8zbZ1qKwrhbA |
| **024** | 主权 AI：关于主权 AI 的调整（**P1** 概念篇） | **已发布** https://mp.weixin.qq.com/s/X_qZ7md1zz0WcvnWl3o4Lw |
| **025** | 主权AI：五条调整路径（eval + 权重探针 A/B） | **已发布** https://mp.weixin.qq.com/s/muao8B9kxFT101epaRhz5g |
| **026** | 主权 AI 专题：答案从哪来——私有数据与调整后的权重 | **已发布** https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg |
| **027** | 主权 AI 训练专题：QLoRA 实战——用 6 条样例教模型一条规则 | **已发布**（2026-12-16） https://mp.weixin.qq.com/s/JLtdJ2Yr-UMm4xyEX3xP3w |
| **028** | 主权 AI 训练专题：一次 QLoRA 微调是怎么做的？——从 JSONL 到 LoRA | **已发布**（2026-12-17） https://mp.weixin.qq.com/s/gB1k15lxQxF22PIwsyYLZQ |
| **029** | 主权 AI 训练专题：从 LoRA 到 GGUF——踩过的坑和解决办法 | **已发布** [公众号原文](https://mp.weixin.qq.com/s/cXe5RQcnYeFgiujFdh64_Q) |
| **030** | 主权 AI 训练专题：Ollama 导入成功，为什么还在吐乱码？ | **已发布** [公众号原文](https://mp.weixin.qq.com/s/lIYaWYq_AWegDBKbaNU6dA) |
| **031** | 主权 AI 训练专题：模型单问答对了，为什么应用里还是 0/2？ | **已发布** https://mp.weixin.qq.com/s/tNWbPYX_Ot2UoSpPQ8iDIA （P1 链收尾；下一程企业 Agent 见 tp-ai-agent `docs/wechat/` #0，**不回改本篇**） |

（022–023：ESR 专题；024–026：**P1** 调整概念、例子和来源辨析；027–031：本机微调先发成果，接着示范训练，再复盘转换和部署，最后辨析两条评测路径。）

**P1 动手交付**：五篇发表顺序、踩坑对照和排版素材见 [027–031 制作清单](wechat-027-qlora-production.md)，逐步操作见 [runbook](027-qlora-train-runbook.md)。阶段 C **2/2** 和训后应用回归 **13/13** 已在 Deploy 通过，见 [`027-qlora-walkthrough-transcript.md`](027-qlora-walkthrough-transcript.md)。

---

## 三、读者路线图（一句话）

```text
01–06 环境/RAG/Web → 07–13 单入口与 eval → 14–20 Deploy 对账与运维
→ **AI-21 系列小结（01～20 收官）**
→ 补充：微调/推理迁移等多用「边界 + eval」写
```