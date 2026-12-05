# 主权 AI-19 正式语料 · C2 一键体检

**篇序**：`SERIES-ARTICLE-MAP.md` §一 · **能力 ID**：C2 · **关联**：14–18 对账、runbook、新机器排障

---

## 一、要练的本事

Deploy 上 **一条命令** 扫清：配置、BOM 库、Chroma 索引、manifest、Ollama 可达与模型是否在机——**5 分钟内知道缺哪一环**（不跑 eval-all）。

## 二、落点

| 落点 | 行为 |
|------|------|
| `sovereign_ai.preflight` | 检查项与汇总 |
| `scripts/sovereign-preflight.cmd` | Deploy 入口 |
| `tests/test_preflight.py` | 可 mock 的单测 |

**检查项（v1）**：`config` · `bom_sqlite` · `chroma_index` · `ingest_manifest`（缺则 WARN）· `ollama_boundary` · `ollama_ping` · `ollama_models`

**不做（本篇）**：替代 eval-all；远程监控/SIEM。

## 三、跟做（Deploy）

```powershell
cd E:\sovereign-ai-repo
.\scripts\sovereign-preflight.cmd
```

全 OK 后再 `ask` / `eval-all`（按需）。

## 四、实现要点（公号 §二）

`scripts/sovereign-preflight.cmd` → `python -m sovereign_ai.preflight` → `run_preflight` 顺序检查 → 打印 `[OK]/[WARN]/[FAIL]` → exit 0/1。不调 ask/eval。

## 五、公号

| 项 | 内容 |
|----|------|
| **标题** | 主权 AI-19：本机一键体检 |
| **图2** | 检查项信息图 |
| **图3** | 实现流程 |
| **图1** | 终端实拍 |

## 六、发表

- [x] 2026-12-05 https://mp.weixin.qq.com/s/qpXLa-GIclK-VA64gkEDlg