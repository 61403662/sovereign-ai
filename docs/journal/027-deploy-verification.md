# 027 · Deploy 验证清单（发正文前）

**027** 是 **P1 动手篇**：离线 QLoRA → Ollama **具名 tag** → 探针 **阶段 C** → **`deploy-verify-p1-baseline.cmd` 13/13**。  
**026** 已发：https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg —— 先弄清来源判读再动手。

## 必做（发表门槛）

在 **`E:\sovereign-ai-repo`**（或你的 Deploy 根）：

| 顺序 | 动作 | 通过标准 |
|------|------|----------|
| 1 | `git pull` | 含 `027-qlora-train-runbook.md`、语料 jsonl |
| 2 | 训前 **`deploy-verify-p1-baseline.cmd`** | exit **0** · **13/13** |
| 3 | 停 Ollama · 离线 QLoRA（见 runbook §2–3） | adapter 自检通过；合并 HF 权重自检通过 |
| 4 | **`ollama create`** 新 tag（**不覆盖**生产 chat） | 手动一问探针句 |
| 5 | raw 无探针 md · **`ingest --prune`** | `ingest-status` 无 stale 探针 md |
| 6 | **`p1-weight-rule-probe.cmd -Phase after-adapter`** | 无检索、无引用，权重召回 **2/2** |
| 7 | 训后 **`deploy-verify-p1-baseline.cmd`** | exit **0** · **13/13**（**fan 26.7/26.8**） |

实录填入：**[`027-qlora-walkthrough-transcript.md`](027-qlora-walkthrough-transcript.md)**（GPU、VRAM、框架、tag、`git log -1`）。

## 建议做（正文对照）

- 训前/训后各截一句 **`health`** 的 **chat** tag（基座 vs adapter）。  
- 可选复核 **`after-base`**（未挂 adapter 时无 ZT-）。

## 不必做

| 项 | 说明 |
|----|------|
| **025 全量 walkthrough** | 025 已发；除非你改了索引/库需复跑 |
| **026 三节 ask 截图** | 026 已论述；027 专注训练链 |
| **audit/health 加深** | 026 §四 规划项，非 027 发表门槛 |

## 配图（有字体环境）

```bash
# 待实现脚本名以制作清单为准
python scripts/render-wechat-027-cover.py
python scripts/render-wechat-027-fig1.py
python scripts/render-wechat-027-fig2.py
python scripts/prepare-wechat-images.py 027
```

## 当前可收口（不等 GPU · 2026-12-14）

在 **索引已无探针 md** 的前提下，Deploy 上 **A/B 验证** 若已 **2/2**，可记 **`027-deploy-record.md`** + **`027-qlora-walkthrough-transcript.md`** 训前与 A/B 段；**阶段 C / 训后 13/13** 留空至训练后。

建议再跑一遍 **收口子**（确认 ingest 变动后仍绿）：

```powershell
cd E:\sovereign-ai-repo
git pull
.\scripts\deploy-verify-p1-baseline.cmd
.\scripts\p1-weight-rule-probe.ps1 -Phase after-base
git log -1 --oneline
```

通过后把 **git rev** 补进实录表头。

## 027 发文最低标准（编辑自检）

- [ ] `027-qlora-walkthrough-transcript.md` 已填（非占位）  
- [ ] 封面 + 图1 + 图2 `assets/wechat-ready-027/`  
- [ ] 正文 **026** 链接为已发 URL  
- [ ] 发表后回填 `SERIES-ARTICLE-MAP.md`