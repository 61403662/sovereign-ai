# 主权 AI-17 正式语料 · A4 检索诚实拒答

**篇序**：`SERIES-ARTICLE-MAP.md` · **能力 ID**：A4 · **关联**：S2 规矩只信语料、07 未包含提示、16 manifest

---

## 一、要练的本事

16 解决 **「哪些 md 进了索引」**；17 解决 **「检索离题时，别靠模型『懂事』，要先拦在 chat 外面」**。

07 提示词可要求拒答，但沾边检索仍会进 chat；17 在 chat 前用 top-1 距离硬闸，可 probe 验。top-1 重排距离过大时（离题问 vs 真在 md 里的问），**固定模板拒答**，`rag_rejected: true`，不编造、不长篇引用走偏段落。

**两层防线**：关阈时 eval 火星题可走 **模型** 拒答（qa L7）；开阈时 **硬拒答** 由距离闸刀保证（`rag_honesty`）。

---

## 二、落点

| 落点 | 行为 |
|------|------|
| `SOVEREIGN_RAG_MAX_DISTANCE` | 环境变量设最大 top-1 距离（cosine distance，越大越不相似） |
| `config/rag.yaml` `rag_max_distance` | 默认 `null` = 关闭；与 env 二选一，env 优先 |
| `sovereign_ai/ask/rag_reject.py` | 判定 + `build_rag_reject_result()` |
| `retrieve_rag_hits()` + `ask_rag` | 重排后、chat 前闸刀 |
| `/health` | `rag_max_distance`、`rag_reject_enabled` |
| `eval/rag_honesty.example.jsonl` | 火星 `expected_rag_rejected: true` + 抽检 `false` |
| `scripts/rag-distance-probe.cmd` | 打印 `top_distance` / `top_source`，定阈用 |
| `scripts/rag-honesty-eval.cmd` | 默认阈 0.38（可被环境覆盖），跑 2 题 |

**不做**：换 rerank 算法大全；云端拒答 API；改 BOM/SQL 路由。

---

## 三、跟做（Deploy）

```powershell
cd E:\sovereign-ai-repo
git pull
.\scripts\rag-distance-probe.cmd "火星上风机检验标准是什么？"
.\scripts\rag-distance-probe.cmd "每批尺寸抽检至少几件？"
```

记下两问 `top_distance`，阈应 **大于抽检、小于火星**（示例 Deploy：**0.339 / 0.395** → 阈 **0.38**）。

```powershell
$env:SOVEREIGN_RAG_MAX_DISTANCE = "0.38"
.\scripts\rag-honesty-eval.cmd
```

应 **2/2**。

```powershell
Remove-Item Env:SOVEREIGN_RAG_MAX_DISTANCE -ErrorAction SilentlyContinue
.\scripts\eval-all.cmd
```

应 **13/13**（阈关）。

可选：`serve` 重启后 health 在 **设阈时** 见 `rag_reject_enabled: true`。

---

## 四、边界

| 项 | 说明 |
|----|------|
| 换 `data\raw` / re-ingest | **必须重跑 probe**，阈不能写死一辈子 |
| eval-all vs honesty | 全回归 **不关阈**；诚实拒答 **独立 jsonl** |
| compound | 仅 **文档半句** 走 RAG 闸刀，价钱半句仍 SQL |
| 拒答答句 | 模板「上下文未包含相关信息。」；无 chat 则无新 cite |
| 下一篇 | **B 线推迟**；BOM 进本机见 14；B1+B2 合并候选见 `SERIES-ARTICLE-MAP.md` |

---

## 五、与公众号分工

| 文档 | 读者 | 内容 |
|------|------|------|
| **`017-wechat-body.txt`** | 公众号 | 开篇、跟做、Deploy 实拍叙述、边界 |
| **本文件** | 编辑/仓库 | 能力、落点表、验收、不发读者 |

---

## 六、验收清单

- [x] probe 火星 0.395 / 抽检 0.339
- [x] `rag-honesty-eval` 2/2（阈 0.38）
- [x] eval-all 13/13（阈关）
- [x] `pytest tests/test_rag_reject.py` 绿
- [ ] 公众号 `017-wechat-body.txt` 已发

**已知修复**：`retrieve_rag_hits` 重构后 `ask_rag` 补 `make_ollama_client`（`fc00932`）。