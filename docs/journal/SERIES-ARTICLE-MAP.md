# 主权 AI 公众号 · 能力实践 ↔ 篇序（14 起）

**约定**（2025-11 定）：**每实践一个技术要点（A/B/C 表中的一行）= 一篇公众号**（系列小结除外）。  
07–13 已发，不返工。**Phase 2 主系列**：14–20 已发；**BOM 快照（B1+B2）不单列主篇**；**下一篇 AI-21 = 系列小结**（2025-12 定）。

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
| 8 | **AI-21** | — | **Phase 2 小结**（14–20 地图 + Deploy；**非** 07–21 全系列总复盘） | **进行中** · 不发新能力 ID |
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
| **P1** | 微调 / QLoRA / PEFT | 改权重 vs 改索引；价钱仍只信库 | 边界长文 + 固定 eval 门禁 |
| **P2** | 模型版本与升级回归 | `models.yaml` 变更怎么不翻车 | 补充篇，挂 15 |
| **P3** | Ollama → vLLM（或同类） | 只换推理 `base_url`，业务不动 | 运维补充 |
| **P4** | 多语言 / 领域语料 | 换 ingest 后重 probe、重阈 | 案例文，挂 16–17 |
| **P5** | B3 多快照对比 | 两路径问同一句 | runbook 或短文 |
| **P6** | ODBC / 企业连接器 | 仍只读 | 能力表「暂不」；真做再评估 |

---

## 三、读者路线图（一句话）

```text
07–13 单入口与路由 → 14–17 答前四柱 + 拒答 → 18 答后留痕
→ 19–20 运维体检与配置边界 → **AI-21 系列小结**（BOM 快照改补充）
→ 补充：微调/推理迁移等多用「边界 + eval」写
```