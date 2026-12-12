# 027 · QLoRA + 探针 C — Deploy 实录（发表前填写）

**机器**：`E:\sovereign-ai-repo`（或 _______________）  
**日期**：_______________  
**git**：`git log -1 --oneline` → _______________

## 训前

| 项 | 值 |
|----|-----|
| `deploy-verify-p1-baseline.cmd` | exit _____ · eval _____/13 |
| chat（基座）tag | |
| embed tag | |

## 训练

| 项 | 值 |
|----|-----|
| GPU | |
| 峰值 VRAM | |
| 框架（Unsloth / 其他） | |
| 语料 | `p1_synthetic_rule.train.example.jsonl` · _____ 条 |
| epoch / 步数 | |
| adapter 输出路径 | |

## Ollama

| 项 | 值 |
|----|-----|
| 新 tag（勿覆盖生产） | |
| Modelfile `FROM` | |
| 手动一问（探针句） | 答：_______________ |

## 探针 C（索引无探针 md）

| 项 | 值 |
|----|-----|
| `ingest-status` stale | |
| `after-base`（可选复核） | pass / fail |
| `after-adapter` | pass / fail · 无引用：是 / 否 |

## 训后门禁

| 项 | 值 |
|----|-----|
| `deploy-verify-p1-baseline.cmd` | exit _____ · eval _____/13 |
| fan 价钱 | 26.7 / 26.8 仍正确：是 / 否 |

## 一句话结

_______________________________________________