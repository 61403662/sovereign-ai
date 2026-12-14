# 027 · QLoRA + 探针 C — Deploy 实录（发表前填写）

**机器**：`E:\sovereign-ai-repo`  
**日期**：2026-12-14  
**git**：`git log -1 --oneline` → _（`git pull` 后填写）_

## 训前

| 项 | 值 |
|----|-----|
| `deploy-verify-p1-baseline.cmd` | exit **0** · eval **13/13** |
| chat（基座）tag | `qwen2.5:7b-instruct-q4_K_M` |
| embed tag | `nomic-embed-text` |

## 探针 A/B（027 动手前验证 · 2026-12-14）

| 阶段 | 命令 | 结果 |
|------|------|------|
| A | `with-doc`（raw 有探针 md，ingest 后） | **2/2** · 肉眼：**ZT-** + 引用探针 md |
| B | 删 raw + `ingest --prune` → `after-base` | **2/2** · 肉眼：无 ZT- 专章答意 |
| 索引收束 | `ingest-status` | **182** chunks · **6** files · stale none |

## 训练

| 项 | 值 |
|----|-----|
| GPU | _待填_ |
| 峰值 VRAM | _待填_ |
| 框架（Unsloth / 其他） | _待填_ |
| 语料 | `p1_synthetic_rule.train.example.jsonl` · **6** 条 |
| epoch / 步数 | _待填_ |
| adapter 输出路径 | _待填_ |

## Ollama

| 项 | 值 |
|----|-----|
| 新 tag（勿覆盖生产） | _待填（示例 `…-p1-zt`）_ |
| Modelfile `FROM` | `qwen2.5:7b-instruct-q4_K_M` |
| 手动一问（探针句） | 答：_待填_ |

## 探针 C（索引无探针 md）

| 项 | 值 |
|----|-----|
| `ingest-status` stale | **none**（2026-12-14 B 后） |
| `after-base`（可选复核） | **pass** 2/2 |
| `after-adapter` | _待填_ · 无引用：_待填_ |

## 训后门禁

| 项 | 值 |
|----|-----|
| `deploy-verify-p1-baseline.cmd` | exit _待填_ · eval _待填_/13 |
| fan 价钱 | 26.7 / 26.8 仍正确：_待填_ |

## 一句话结

训前 **13/13** + 探针 **A/B** 已在 Deploy 跑通；**阶段 C + 训后 13/13** 待 QLoRA 与 `ollama create` 后补。