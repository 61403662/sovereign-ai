# 主权 AI-14 公众号制作清单（内部）

母稿：`014-formal-corpus.md`

## 系列决策

- **14 先做**：少点一轮的两段答（`SOVEREIGN_AUTO_COMPOUND`）
- **15+**：只读连外部 BOM/报价（支柱 H）

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-14：问号分两句，少点一轮 |
| **摘要** | 双意图 + 问号拆两半时可直接 compound；默认仍 13；开关 + auto-compound-eval |

## 发文前

- [ ] Deploy：`AUTO_COMPOUND=1` 下 ask compound；`AUTO=0` 仍 clarify
- [ ] auto-compound-eval 1/1；clarify-eval / eval-all / compound-eval 仍绿
- [ ] 正文写清 13 与 14 开关，避免读者以为 13 文失效

## 跟做最短路径

```powershell
git pull
.\scripts\auto-compound-eval.cmd
$env:SOVEREIGN_AUTO_COMPOUND="1"
.\scripts\ask.cmd "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
$env:SOVEREIGN_AUTO_COMPOUND="0"
.\scripts\ask.cmd "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
.\scripts\clarify-eval.cmd
.\scripts\eval-all.cmd
```