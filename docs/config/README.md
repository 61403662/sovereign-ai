# Config files (Deploy)

Git 仓库里只有 **模板**；**Deploy 本机** 维护真实 `models.yaml`（gitignore）。**`/health`** 与 **`sovereign-health.cmd`** 会回显 **实际读的是哪份文件** 和关键开关。

| 文件 | 作用 |
|------|------|
| `config/models.yaml` | Ollama URL、chat/embed 模型名、档位说明（从 `models.example.yaml` 复制） |
| `config/rag.yaml` | 切块、`collection`、引用条数、`rag_max_distance` 默认 |
| `config/rag.yaml` + env | `SOVEREIGN_RAG_MAX_DISTANCE` 覆盖 yaml 中的拒答阈 |
| 环境变量 | `SOVEREIGN_BOM_DB`、`SOVEREIGN_ASK_AUDIT`、`SOVEREIGN_OLLAMA_LOCAL_ONLY` 等见 runbook |

**索引与语料路径**（非 yaml）：`data/raw` → ingest → `storage/chroma`；清单 `storage/ingest_manifest.json`（health 里 `ingest_manifest*`）。

**核对习惯**：改 config 或 env 后 → `sovereign-preflight.cmd` → `sovereign-health.cmd`（或 serve 运行时 `GET /health`）→ 再 `ask` / `eval-all`。