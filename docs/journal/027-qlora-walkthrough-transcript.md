# 027 · QLoRA + 探针 C — Deploy 实录（发表前填写）

**机器**：`E:\sovereign-ai-repo`  
**日期**：2026-12-14（训前与 A/B）；2026-12-16（Ollama、C、训后门禁）  
**阶段 C 评测版本**：`d1c2df5`（无检索评测）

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

## Ollama（2026-12-16）

| 项 | 值 |
|----|-----|
| 新 tag（未覆盖生产） | `qwen2.5:7b-instruct-p1-zt-intact` |
| Modelfile `FROM` | `./p1-zt-f16-intact.gguf`（从通过自检的 HF merge 直接转换，339 个张量） |
| Ollama chat 探针 | 「P1 探针里批号前缀是什么？」→「必须使用 ZT- 前缀。」· **PASS** |

## 探针 C（只问模型，不检索 · 2026-12-16）

| 项 | 值 |
|----|-----|
| 索引状态 | **6** 文件、**182** chunks、**无 stale**，清单无探针 md |
| `after-adapter` | **2/2** · 无检索、无引用，使用 `qwen2.5:7b-instruct-p1-zt-intact` |
| 评测范围 | 发送两道原题，只测权重召回；不是让生产 RAG 在无文档时回答 |

## 训后门禁

| 项 | 值 |
|----|-----|
| `preflight` / `health` | **8 项通过、0 警告** / `ok: true`，确认 chat tag 为训后模型 |
| `deploy-verify-p1-baseline.cmd` | **PASSED** · RAG **7/7** + SQL **6/6** = **13/13** |
| fan 价钱 | XF-120 **26.7 CNY**、XF-200 **26.8 CNY** 的 SQL 检查均通过 |

## 一句话结

训前 **13/13**、探针 **A/B**、训后 **Ollama 单问**、无检索探针 C **2/2** 和应用回归 **13/13** 均已在 Deploy 通过。