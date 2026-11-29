# 主权 AI-14：不问「同时」，也能两段答（规划）

> Phase 2 见 **`docs/PHASE2-ROADMAP.md`**。系列 **14 先做本篇**；「只读连外部库」顺延 **15+**（支柱 H）。
>
> **实现状态**：Deploy 已验收；公众号正文 `014-wechat-body.txt`。

## 开篇

**AI-12**：用户说「同时」→ **compound**。**AI-13**：没说「同时」、又像两样都要 → **clarify**，用户点「两个都要」再 compound。

现场吐槽：「我都用问号分两句了，还要我多点一次？」

**AI-14**：在 **能靠标点拆成两半** 且仍是 **13 那种双意图含糊** 时，**直接 compound**，少一轮澄清。拆不开或你关开关 → 仍走 13。

---

## 一、什么时候自动两段答？

同时满足（与 12/13 不打架）：

| 条件 | 说明 |
|------|------|
| 双意图 | 文档词 + 询价词，非 10 价赢，无 12 连接词 |
| 可拆句 | `？` `?` `；` `;` 分成两段非空 |
| 开关 | `SOVEREIGN_AUTO_COMPOUND=1`（默认 0，保留 13 行为） |

**仍 clarify**：双意图但 **一整句没有标点可拆**（eval：`clarify_trigger` 可换此类句）。

**仍 12**：有「同时」等 → 不经过 14 规则，原 compound。

---

## 二、和 13 的关系

- **13 不删**：澄清 + `--choice` + serve 三按钮仍在；默认配置下 13 公众号跟做不变。
- **14 是可选加速**：Deploy 设 `SOVEREIGN_AUTO_COMPOUND=1` 后，典型两问句 **一句直达 compound**。
- 将来若默认改 1：在 14 文中写明，并保留 `=0` 回退。

---

## 三、验收

```powershell
git pull
# 13 行为（默认）
.\scripts\ask.cmd "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
# → clarify

$env:SOVEREIGN_AUTO_COMPOUND="1"
.\scripts\ask.cmd "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
# → compound，26.7 + 两段标题

.\scripts\auto-compound-eval.cmd
.\scripts\clarify-eval.cmd   # 脚本内强制 AUTO_COMPOUND=0，不受你刚开 14 的会话环境影响
.\scripts\eval-all.cmd
.\scripts\compound-eval.cmd
```

---

## 四、边界

- 只认 **标点拆句**，不是 NLU 随意切。
- 拆完仍用 12 同一套 `split_compound_parts` / `_ask_compound`。
- **外部库** 留 15+，本篇不讲。

---

## 附录

| 项 | 建议 |
|----|------|
| **标题（拟）** | 主权 AI-14：问号分两句，少点一轮 |
| **代码** | `compound.should_auto_compound`, `SOVEREIGN_AUTO_COMPOUND` |
| **eval** | `eval/auto_compound_qa.example.jsonl` |
| **公众号正文** | `docs/journal/014-wechat-body.txt` |
| **制作清单** | `docs/journal/wechat-14-production.md` |