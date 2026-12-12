# 025 · deploy-verify-025-walkthrough 实录（Deploy）

**环境**：`E:\sovereign-ai-repo` · chat `qwen2.5:7b-instruct-q4_K_M` · embed `nomic-embed-text`

**命令**：

```powershell
git pull
.\scripts\restore-incoming-inspection-sample.cmd   # 可选，md 曾改坏时
.\scripts\deploy-verify-025-walkthrough.cmd
echo exit=$LASTEXITCODE
```

**结果**：**exit=0**（2026-12-11/12）· 收尾 **`P1 baseline verification PASSED`** · **`025 Deploy walkthrough FINISHED`** · **eval-all 13/13**（qa 7/7 + fan 6/6）

**说明**：若曾用 `*> storage\logs\...` 重定向，日志里中文问句可能显示乱码，**以 exit 与 PASS 行为准**。新版 `cmd` 内置 UTF-8 `--log`。

**git rev**（仓库侧最新 walkthrough 修复）：`b1f83ad` — Deploy 跑通时请以你机 `git log -1 --oneline` 为准。

---

## 各段（摘要 · 可贴公众号）

| 段 | 结论 |
|----|------|
| **EX1** | 从 samples 恢复检验 md → 改 5→6 件 → stale → re-ingest → ask → **恢复 5 件** |
| **EX2** | `rag_probe` 算阈 → 临时 `SOVEREIGN_RAG_MAX_DISTANCE` → 火星题 → **qa.sample 7/7** |
| **EX3** | 材料费 **`[route: sql]`** → **fan_qa 6/6** |
| **EX4** | `SOVEREIGN_SQL_NL_FORMAT=1` 下 ask 润色演示 → **eval-all 仍 13/13** |
| **EX5 A/B** | 探针 md with-doc（ZT- + 引用）→ 删 md prune → 基座 **无 ZT-**；**阶段 C adapter 未训** |
| **收尾** | `deploy-verify-p1-baseline` 再次 **13/13** |

---

## 收尾 baseline（终端原文片段）

```text
=== total 13/13 passed ===
OK: eval-all
P1 baseline verification PASSED.
025 Deploy walkthrough FINISHED.
```

---

**例 5C**：adapter + `p1-weight-rule-probe.ps1 -Phase after-adapter` — **待 GPU 训练后补**。