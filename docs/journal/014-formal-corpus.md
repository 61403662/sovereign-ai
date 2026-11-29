# 主权 AI-14：价钱只读接进来（支柱 H · POC）

> Phase 2 见 **`docs/PHASE2-ROADMAP.md`**。**正文主攻**：`SOVEREIGN_BOM_DB` 指向**外部只读 SQLite**，`ask` 仍一条入口、仍 `route: sql`，数仍模板/SQL，不经云端编。**附录**：`014-supplement-auto-compound.txt`（问号少点一轮，非 14 主标题）。

## 开篇

**AI-09**：CSV **灌进**本库 `fan_bom.db`。运维天天问：**数在 ERP 导出盘 / 共享盘上，不想每次 copy 进 storage，能不能只读指过去？**

**AI-14**：环境变量 **`SOVEREIGN_BOM_DB=绝对路径`**；打开后连接 **`mode=ro`**，引用行带真实路径；**`/health`** 显示 `bom_db_external` / `bom_read_only`。仍是同一套 schema 与 SQL 意图，不是第三路由。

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
| **标题（拟）** | 主权 AI-14：价钱只读接进来 |
| **代码** | `sovereign_ai/bom/db.py` · `bom_citation_text()` |
| **eval** | `external_bom_qa.example.jsonl` |
| **公众号正文** | `014-wechat-body.txt`（待发，Deploy 验收后定稿） |
| **补充** | `014-supplement-auto-compound.txt` |