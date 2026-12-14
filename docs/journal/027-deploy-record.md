# 027 · Deploy 实录（验证进行中）

**机器**：`E:\sovereign-ai-repo`  
**验证日**：2026-12-14  

**范围**：训前门禁 + 探针 **A/B**（阶段 **C** 待 QLoRA + `ollama create`）。

---

## 训前门禁

`deploy-verify-p1-baseline.cmd` → **exit=0** · **P1 baseline verification PASSED** · **13/13**

| 项 | 值 |
|----|-----|
| chat | `qwen2.5:7b-instruct-q4_K_M` |
| embed | `nomic-embed-text` |
| preflight | 8 checks, 0 warn |
| ingest（本段验证开始前） | 182 chunks · manifest **6** files |

## 阶段 A · with-doc

1. `Copy-Item data\samples\p1-synthetic-train-rule.md data\raw\`  
2. `ingest.cmd` → **185** chunks  
3. `p1-weight-rule-probe.ps1 -Phase with-doc` → **2/2 passed**  
4. 肉眼 ask「P1 探针里批号前缀是什么？」→ **ZT-** · 引用 `data/raw/p1-synthetic-train-rule.md#…`

## 阶段 B · 删文档 + 基座

1. `Remove-Item data\raw\p1-synthetic-train-rule.md`  
2. `ingest.cmd --prune` → **Pruned 3 stale** · **182** chunks · **6** files  
3. `ingest-status` → stale **none** · 无探针 md  
4. `p1-weight-rule-probe.ps1 -Phase after-base` → **2/2 passed**  
5. 肉眼 ask 同问句 → 拒答式 · 引用 `incoming-inspection-sample.md`（无 ZT- 专章）

## 配置恢复

- `models.yaml` **chat** 已改回基座（曾试 `-p1-zt` → Ollama **404**，因未 `ollama create`）  
- `ollama list`：仅 `qwen2.5:7b-instruct-q4_K_M`、`nomic-embed-text`

## 待完成（027 动手验证闭环）

| 项 | 状态 |
|----|------|
| 离线 QLoRA + adapter 目录 | 未做 |
| `ollama create …-p1-zt` | 未做 |
| `p1-weight-rule-probe.ps1 -Phase after-adapter` | 未做 |
| 训后 `deploy-verify-p1-baseline.cmd` **13/13** | 未做 |

索引保持 **无探针 md** 即可直接做 **C**（无需再跑 A，除非要复现对比）。

**git rev**（验证日建议 `git pull` 后记）：`_______________`