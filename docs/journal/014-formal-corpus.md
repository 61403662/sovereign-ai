# 主权 AI-14：材料费在盘上的 .db，本机只读问（支柱 H · POC）

> 系列编辑原则见 **`docs/journal/SERIES-EDITORIAL.md`**。本篇是 **「数从哪来、谁说了算」** 的续篇，不是新路由科普。  
> **代码**：`SOVEREIGN_BOM_DB` 只读 SQLite。**附录**：`014-supplement-auto-compound.txt`（一句带过即可）。

## 开篇

**主权 AI 的一条规矩**：材料费 **只能来自你指定的结构化库**，模型 **不许估**。Phase 2 一直在练这件本事：07 分路、09 私有 CSV 灌库，都是在说 **口径留在本机**。

现场下一问往往是：**数已经在 IT 给的 `.db` 快照里**，还要不要再 import 一份进 `storage`？**AI-14** 的做法：**同一条 `ask`，用 `SOVEREIGN_BOM_DB` 只读打开外部 SQLite**——不改写、不回写、不把路径推进 Git；**`/health` 一眼看出当前读的是哪份库**。这是 **数据主权在 BOM 侧的延伸**，不是又多了一种 `[route: xxx]`。

---

## 一、与 09 的分工

| | 09 私有 CSV | 14 外部只读库 |
|--|-------------|----------------|
| 数据从哪来 | 本机 CSV 导入 | 已有 `.db` 或 IT 下发的 SQLite 快照 |
| 谁写库 | `bom-import` 写 storage | **不写**；只读打开 |
| 适用 | 你有 CSV 管线 | 你已有 SQLite 文件/夜间导出 |
| 问法 | 同左 | 同左 `[route: sql]` |

**不做**：ODBC 在线连 ERP、双向同步、云端估价（仍 Phase 2 禁区）。

---

## 二、跟做

```powershell
git pull
.\scripts\bom-init.cmd                    # 默认库仍在，eval-all 用默认
.\scripts\build-external-bom-demo.cmd     # 生成样例 external 库（27.4 ≠ 26.7）
$env:SOVEREIGN_BOM_DB = "E:\sovereign-ai-repo\data\samples\fan\fan_bom.external.example.db"
.\scripts\ask.cmd "做一台 XF-120 材料费多少钱？"
# → 合计 27.4，引用外部路径

Invoke-RestMethod http://127.0.0.1:8787/health
# bom_db_external: true, bom_read_only: true

.\scripts\external-bom-eval.cmd
.\scripts\eval-all.cmd                    # 不设 SOVEREIGN_BOM_DB 时仍 26.7 / 13/13
```

生产常用：IT 把 `fan_bom.db` 落到固定盘符，终端或 serve 启动脚本里设 `SOVEREIGN_BOM_DB`。

---

## 三、附录（不讲为主文）

见 **`014-supplement-auto-compound.txt`**：`SOVEREIGN_AUTO_COMPOUND=1` 时问号拆句少一轮 clarify。代码已合入，适合写在 14 文末一小节或 13 增补。

---

## 附录

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-14：材料费在盘上的 .db，本机只读问 |
| **代码** | `sovereign_ai/bom/db.py` · `bom_citation_text()` |
| **eval** | `external_bom_qa.example.jsonl` |
| **公众号正文** | `014-wechat-body.txt`（待发，Deploy 验收后定稿） |
| **补充** | `014-supplement-auto-compound.txt` |