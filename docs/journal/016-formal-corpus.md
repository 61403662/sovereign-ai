# 主权 AI-16 正式语料 · A3 ingest 清单

**篇序**：`SERIES-ARTICLE-MAP.md` · **能力 ID**：A3 · **关联**：S10 prune、15 health

---

## 一、要练的本事

15 回答 **「话从哪台 Ollama 来」**；16 回答 **「规格走 md 时，哪些文件、何时进了向量库」**。

改 `data\raw`、跑 ingest 之后，读者需要 **不打开 Chroma** 也能核对：上次入库时间、每个 md 的 mtime、chunk 数；改了 md 没 re-ingest 时，`--status` 标 **stale_on_disk**。

---

## 二、落点

| 落点 | 行为 |
|------|------|
| `storage/ingest_manifest.json` | ingest 成功结束后写入（gitignore） |
| `python -m sovereign_ai.ingest --status` | 只读打印清单；`--json` 输出全文 |
| `scripts/ingest-status.cmd` | Deploy 快捷入口 |
| `/health` | `ingest_manifest*` 摘要（无 manifest 则 `ingest_manifest: false`） |

与 **S10 `--prune`**：manifest 记「应有哪些文件」；prune 删「盘里没了的 chunk」。改 md 内容需 **re-ingest**，status 靠 mtime 提示 stale。

---

## 三、跟做（Deploy）

```powershell
cd E:\sovereign-ai-repo
git pull
.\scripts\ingest.cmd
.\scripts\ingest-status.cmd
```

可选：touch 一个 md 后再 status，应出现 `stale_on_disk`。

```powershell
Invoke-RestMethod http://127.0.0.1:8787/health | ConvertTo-Json -Depth 4
```

应有 `ingest_manifest: true` 及 `ingest_manifest_chunks` 等。

回归不变：`.\scripts\eval-all.cmd`

---

## 四、验收清单

- [x] ingest 结束打印 `Manifest: ...ingest_manifest.json`
- [x] `--status` 列出文件与 chunk 数
- [x] health 含 ingest_manifest 字段
- [x] `pytest tests/test_ingest_manifest.py` 绿
- [ ] 公众号 `016-wechat-body.txt`