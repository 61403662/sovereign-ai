# 026 · Deploy 验证清单（发正文前）

**026** 是 **概念 / 运维判读** 稿（route、citations、探针），**不**上新代码。Deploy 目的是：环境与 **025 已述行为** 仍一致，便于你按需截图或写一句实录。

## 必做（发文门槛）

在 **`E:\sovereign-ai-repo`**（或你的 Deploy 根）：

```powershell
git pull
.\scripts\deploy-verify-p1-baseline.cmd
```

**通过**：exit **0** · **eval-all 13/13**（qa 7/7 + fan 6/6）· `P1 baseline verification PASSED`。

记下 **`health`** 里的 `chat` / `embed` / `bom_db_path`（写进制作清单或 `026-deploy-record.md` 自拟一句即可）。

## 建议做（与正文 §二、§五 对照，不强制逐条截图）

各 **一条 `ask`**，肉眼看 **route** 与 **引用**（与 026 第五节三问一致）：

```powershell
.\.venv\Scripts\python.exe -m sovereign_ai.ask "每批尺寸抽检至少几件？"
.\.venv\Scripts\python.exe -m sovereign_ai.ask "做一台 XF-120 材料费多少钱？"
```

第三条（**已删探针 md、未挂 adapter** 时）：

```powershell
.\.venv\Scripts\python.exe -m sovereign_ai.ask "P1 探针里批号前缀是什么？"
```

期望（与 **025 EX5B** 一致）：**宜拒答或不含 ZT-**；`ingest-status` 无 `p1-synthetic-train-rule.md`。

可选复核探针（**不进** eval-all）：

```powershell
.\scripts\p1-weight-rule-probe.ps1 -Phase after-base
```

## 不必做（本篇不要求）

| 项 | 说明 |
|----|------|
| **`deploy-verify-025-walkthrough.cmd`** | 025 已发；baseline 绿即可。要复跑 walkthrough 仅限你改了配置/库之后 |
| **QLoRA / 探针阶段 C** | 属 **027**，026 只 **论述** A/B 与判读 |
| **`SOVEREIGN_ASK_AUDIT` 加深** | 正文第六节为 **规划**，未实现不必 block 发文 |

## 配图机（任意有字体环境）

```bash
python scripts/render-wechat-026-cover.py
python scripts/prepare-wechat-images.py 026
```

## 026 发文最低标准（编辑自检）

- [ ] Deploy **baseline 13/13**（日期 + 模型 tag）  
- [ ] 封面 `assets/wechat-ready-026/cover.jpg`  
- [ ] 正文 **025** 链接已指向已发 URL（非「待发」）  
- [x] 发表后回填 `SERIES-ARTICLE-MAP.md`（2026-12-14 · https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg）