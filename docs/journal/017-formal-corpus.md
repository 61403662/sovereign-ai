# 主权 AI-17 · A4 检索诚实拒答

**篇序**：AI-17 · **能力**：A4

## 本事

规矩语料不够近时，**不靠模型「懂事」**，而是 **top-1 距离超阈 → 固定拒答**，不调 chat。eval 火星题 + 一道正常题锁定行为。

## 落点

- `SOVEREIGN_RAG_MAX_DISTANCE` / `config/rag.yaml` `rag_max_distance`
- `sovereign_ai/ask/rag_reject.py`
- `/health`：`rag_max_distance`、`rag_reject_enabled`
- `eval/rag_honesty.example.jsonl` + `scripts/rag-honesty-eval.cmd`（默认阈 0.38，可 probe 调校）
- `scripts/rag-distance-probe.cmd`

## Deploy

```powershell
.\scripts\rag-distance-probe.cmd "火星上风机检验标准是什么？"
.\scripts\rag-distance-probe.cmd "每批尺寸抽检至少几件？"
$env:SOVEREIGN_RAG_MAX_DISTANCE = "0.38"
.\scripts\rag-honesty-eval.cmd
.\scripts\eval-all.cmd
```

默认 **yaml 关闭**，eval-all 仍 13/13；诚实拒答用独立 eval 验收。

## 验收

- [x] probe 两问距离有差距（火星 0.395 / 抽检 0.339）
- [x] rag-honesty-eval 2/2（阈 0.38）
- [x] eval-all 13/13（阈关）