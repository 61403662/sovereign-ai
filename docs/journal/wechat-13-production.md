# 主权 AI-13 公众号制作清单（内部）

**状态：已发布（2026-11-28 / 2026-11-29）**

母稿：`013-formal-corpus.md` · 可粘贴正文：`013-wechat-body.txt`

## 元信息

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-13：先澄清，再回答 |
| **摘要** | 一句像要两样又说不死时，先选文档/价钱/都要，再答；数走库、规矩走文档。 |
| **封面** | `assets/sovereign-ai-13-cover-v1.jpg`（见下「封面文案」；勿用 12 复合答封面） |

## 前置（发文前）

- [x] Deploy：eval-all 13/13、compound-eval 1/1、clarify-eval 1/1  
- [x] CLI clarify + `--choice compound`  
- [x] serve 三按钮（用户已实拍 compound 浏览器）  
- [x] 封面 + 配图上传公众号  

## 封面文案（须与推文标题一致）

| 必显 | 文案 |
|------|------|
| 主标题 | **主权 AI-13**（AI-13 橙色，与 10–12 同系） |
| 副标题 | **先澄清，再回答**（不要用「复合答」「同时」当 13 主视觉） |
| 画面中心 | 一句含糊问 → **`[route: clarify]`** → 三个并列选项（文档 / 价钱 / 都要），或三岔路 |
| 底标 | **系列手记·澄清再问**（12 是「两段答复」，13 要区分） |

**不要出现在 13 封面上的主信息**：`route: compound`、`同时`、RAG+SQL 双箭头并排（那是 12 的故事；13 是**先选路，第二轮再答**）。

## 配图

| 图 | 建议内容 | 素材来源 |
|----|----------|----------|
| 封面 | 上表；`assets/sovereign-ai-13-cover-v1.jpg` | 生成或改图 |
| 图1 | `[route: clarify]` + 三选项终端 | Deploy 已跑通，可重截 |
| 图2 | 10 / 12 / 13 分工表 | 示意图或 ppt |
| 图3 | `--choice compound` 两段 + 26.7，或浏览器 compound | **已有浏览器实拍** + CLI |
| 图4 | clarify-eval 1/1 + eval-all 13/13 同屏 | 终端拼接 |
| 图5 | 边界：规程「未包含」+ BOM 仍有数 | compound 输出节选 |

## 文末预告（14，可原样贴）

下一篇（公众号可原样贴 `013-wechat-body.txt` §六）：**还会有 AI-14**——① 不说「同时」、少点一轮也想两段答；② 价钱只读接外部库，仍本机 ask。

## 最短跟做

```powershell
git pull
.\scripts\ask.cmd "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
.\scripts\ask.cmd "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？" --choice compound
.\scripts\clarify-eval.cmd
.\scripts\eval-all.cmd
.\scripts\compound-eval.cmd
```

## 发表前勾选

- [x] 正文与 `013-wechat-body.txt` 一致（发表前删「发前脱敏」段或缩为一句）  
- [x] 截图无内网主机名  
- [x] 12 文末预告已改成 13（若 12 已发可不动）  
- [x] GitHub 链接可访问  

## 发布后（可选）

- [ ] 公众号链接记入本文件或 `PHASE2-ROADMAP.md` 系列表  
- [ ] `git commit`：`013-wechat-body.txt` 定稿、`sovereign-ai-13-cover-v1.jpg`、本清单  
- [ ] 14 选题拍板：自动两段答 vs 只读外部库，谁先写  