# 主权 AI-14 公众号制作清单（内部）

母稿：`014-formal-corpus.md` · 可粘贴正文：`014-wechat-body.txt`

## 系列决策

- **14 先做**：少点一轮的两段答（`SOVEREIGN_AUTO_COMPOUND`）
- **15+**：只读连外部 BOM/报价（支柱 H）

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-14：问号分两句，少点一轮 |
| **摘要** | 双意图 + 问号拆两半时可直接 compound；默认仍 13；开关 + auto-compound-eval |

## 封面文案（拟）

| 必显 | 文案 |
|------|------|
| 主标题 | **主权 AI-14** |
| 副标题 | **问号分两句，少点一轮** |
| 画面 | 一句两问（？）→ [route: compound]；勿用 13 三按钮当主视觉 |
| 底标 | **系列手记·自动两段答** |

## 发文前

- [x] Deploy：`AUTO_COMPOUND=1` compound；`AUTO=0` clarify（用户已测）
- [x] auto-compound-eval 1/1；clarify-eval（会话 AUTO=1）1/1；eval-all 13/13
- [ ] 封面 · 配图 · 粘贴 `014-wechat-body.txt`
- [ ] 正文写清：默认关开关，13 文不失效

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