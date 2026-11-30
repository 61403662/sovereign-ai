# 主权 AI-15 正式语料 · A2 推理留在本机

**篇序**：`SERIES-ARTICLE-MAP.md` · **能力 ID**：A2 · **关联**：S11 health、07 RAG、08 SQL 润色

---

## 一、要练的本事

14 管的是 **价钱从哪份库来**；15 管的是 **推理从哪台机走**。

RAG 的 embed/chat、SQL 可选润色，都经 `config/models.yaml` 里的 **`ollama_base_url`**。读者需要能 **一眼核对**：现在连的是不是本机 `127.0.0.1:11434`，chat/embed 各用哪个 tag；可选 **`SOVEREIGN_OLLAMA_LOCAL_ONLY=1`**，把非环回地址挡在 ask/ingest 之前，而不是默默把请求发到局域网别台 Ollama。

---

## 二、落点

| 落点 | 行为 |
|------|------|
| `GET /health` | `ollama_base_url`、`ollama_chat_model`、`ollama_embed_model`、`ollama_local_only`、`ollama_local_ok`；`rag_collection` |
| `sovereign_ai/ollama_boundary.py` | `make_ollama_client()` 统一校验；ingest / ask / sql 润色共用 |
| `SOVEREIGN_OLLAMA_LOCAL_ONLY=1` | `models.yaml` 里若是 `http://192.168.x.x:11434` → health `ok: false` + ask 建连前 `ValueError` |
| `scripts/ollama-boundary-check.cmd` | 终端打印上述字段（不上线 Ollama 也能验配置） |

**不做**：云端 OpenAI/Anthropic 开关；Ollama 安装教程重复 01。

---

## 三、跟做（Deploy）

前提：已有 `config/models.yaml`（可从 `models.example.yaml` 复制），Ollama 在 `127.0.0.1:11434`。

```powershell
cd E:\sovereign-ai-repo
git pull
.\scripts\ollama-boundary-check.cmd
```

若 `serve` 已在跑：

```powershell
Invoke-RestMethod http://127.0.0.1:8787/health | ConvertTo-Json
```

应看到 `ollama_base_url` 为 `http://127.0.0.1:11434`（或你本机配置），`ollama_local_ok: true`。

**验收 misconfig（可选，测完关掉变量）**：

```powershell
$env:SOVEREIGN_OLLAMA_LOCAL_ONLY = "1"
# 临时把 models.yaml 的 ollama_base_url 改成局域网 IP 保存后：
Invoke-RestMethod http://127.0.0.1:8787/health
# 期望 ok: false，ollama_local_ok: false
Remove-Item Env:SOVEREIGN_OLLAMA_LOCAL_ONLY -ErrorAction SilentlyContinue
# 改回 127.0.0.1
```

正常回归不受影响：

```powershell
.\scripts\eval-all.cmd
```

---

## 四、边界

- **BOM 仍只信 DB**；本篇不碰 `SOVEREIGN_BOM_DB`。
- **故意**把 Ollama 绑到局域网另一台机做实验时，**不要**开 `OLLAMA_LOCAL_ONLY`。
- **C3**（配置即边界）部分字段已在 health 与 15 同屏露出，不单开篇。

---

## 五、验收清单

- [x] `ollama-boundary-check.cmd` 打印三项模型配置
- [x] health JSON 含 ollama_* 与 `rag_collection`
- [x] `pytest tests/test_ollama_boundary.py` 绿
- [x] eval-all 13/13（未改 RAG 行为）
- [ ] 公众号 `015-wechat-body.txt` + 实拍 health