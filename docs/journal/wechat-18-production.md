# 主权 AI-18 制作清单

**状态：已发布（2026-12-04）**

**链接**：https://mp.weixin.qq.com/s/2kiGwSGdChyBAgTCgjZPvg

| 标题（拟） | 主权 AI-18：问答留痕，记路不记答 |

## 发文前

- [x] Deploy：`SOVEREIGN_ASK_AUDIT=1` ask 后 `storage/audit/ask.jsonl` 有行
- [x] 行内含 `route`，**无** `answer` 字段
- [x] serve 运行时 health `ask_audit: true`
- [x] 正文 `018-wechat-body.txt`
- [x] 配图 fig1/fig3/fig4（五大支柱 + 设计 + 对账）

## 配图

| 图 | 文件 | 段落 | 说明 |
|----|------|------|------|
| 封面 | `wechat-ready-18/cover.jpg` | 头图 | 与 AI-15/16 同版式：主副标题 + 三列卡片 + 底栏标语 |
| 图3 | `wechat-ready-18/fig3.jpg` | **§二 设计** | 开关 → ask 通路 → append jsonl / health |
| 图1 | `wechat-ready-18/fig1.jpg` | **§三** | **五大支柱**（14–18；勿用旧四支柱头图） |
| 图4 | `wechat-ready-18/fig4.jpg` | §三 | health + jsonl 实拍/精修 |
| 图2 | `wechat-ready-18/fig2.jpg` | 可选 | serve UI 示意 |
| 图5 | `wechat-ready-18/fig5.jpg` | §五 | audit vs eval 边界 |

**公众号上传**：Deploy 上 `git pull` 后从 `E:\sovereign-ai-repo\assets\wechat-ready-18\` 选图；生成：`python scripts/prepare-wechat-images.py 18`（Dev/WSL）。

**看 jsonl**：`Get-Content … -Encoding utf8`（避免默认编码乱码）。

## 发布后

- [x] 公众号链接（2026-12-04）
- [x] C1 发文 / S11 留痕（能力表与 SERIES 已更新）