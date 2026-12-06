# 主权 AI-20 正式语料 · C3 配置即边界

**篇序**：`SERIES-ARTICLE-MAP.md` §一 · **能力 ID**：C3 · **关联**：15 Ollama、16 manifest、17 拒答阈、18 audit、19 preflight

---

## 一、要练的本事

**改 config/env 之后**，不用猜：同一套 JSON 在 **serve `/health`** 与 **CLI `sovereign-health`** 里看见 **模型从哪读、集合名、BOM 路径、manifest、阈与开关**。

## 二、落点

| 落点 | 行为 |
|------|------|
| `sovereign_ai.health_snapshot` | `collect_health_payload` + `config_health_fields` |
| `/health` | 调用 `collect_health_payload` |
| `scripts/sovereign-health.cmd` | 无 serve 时也可对账 |
| `docs/config/README.md` | 文件与环境变量地图 |
| `tests/test_health_snapshot.py` | config 块字段 |

**不做（本篇）**：远程配置中心；把 health 当监控大盘。

## 三、跟做（Deploy）

```powershell
.\scripts\sovereign-health.cmd
# 或 serve 起后：
Invoke-RestMethod http://127.0.0.1:8787/health | ConvertTo-Json -Depth 5
```

对照 `docs/config/README.md` 改 `models.yaml` / env 后再跑一次。

## 四、公号

| 项 | 内容 |
|----|------|
| **标题** | 主权 AI-20：配置即边界——health 看见什么 |
| **图2** | health JSON 分组示意（config / 数据 / Ollama / RAG） |
| **图3** | config 文件 ↔ health 字段 映射 |