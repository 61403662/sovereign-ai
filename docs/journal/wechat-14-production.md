# 主权 AI-14 公众号制作清单（内部）

**状态：已发布（2025-11-29）**

母稿：`014-formal-corpus.md` · 正文：`014-wechat-body.txt` · 篇序：`SERIES-ARTICLE-MAP.md`（A1）

## 系列决策（已拍板）

| 层级 | 内容 |
|------|------|
| **AI-14 正文** | 外部只读 BOM：`SOVEREIGN_BOM_DB`、health、27.4 vs 26.7 |
| **非主文** | `014-supplement-auto-compound.txt`（问号 AUTO compound，文末提一句） |

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-14：接入外部 DB |
| **摘要** | 一条 ask，SQL 只读打开外部 fan_bom.sqlite；不进 Git 的真实路径由 Deploy 配置 |

## 发文前

- [x] Deploy：build-external-bom-demo、external-bom-eval 1/1、eval-all 13/13
- [x] health 实拍：bom_db_external / bom_read_only
- [x] 正文发表；AUTO 附录按需

## 发布后

- [x] 公众号：https://mp.weixin.qq.com/s/saVzcbxkMrQzcoJRNo0bdA
- [x] 下一篇 **AI-15** 已发：https://mp.weixin.qq.com/s/0qXm1Va-3emtTrW_C0kOTA

## 配图（已生成）

| 图 | 文件 | 正文位置 | 说明 |
|----|------|----------|------|
| 封面 | `assets/sovereign-ai-14-cover-v1.jpg` | 推文头图 | 主副标题 + 灌库 vs 外链只读 |
| 图1 | `assets/sovereign-ai-14-fig1.jpg` | §一 | 09 灌库 vs 14 指库 |
| 图2 | `assets/sovereign-ai-14-fig2.jpg` | §二 | health + 引用（**可换你 Deploy health 实拍**） |
| 图3 | `assets/sovereign-ai-14-fig3.jpg` | §三 | eval/27.4（**可换终端实拍**） |
| 图5 | `assets/sovereign-ai-14-fig5.jpg` | §四边界 | ODBC/只读边界示意 |

本地路径：`E:\sovereign-ai-repo\assets\` 或 `git pull` 后同级目录。

## 封面

主标题 **主权 AI-14**，副标题 **接入外部 DB**；已用 `sovereign-ai-14-cover-v1.jpg`。

## 跟做最短路径

```powershell
git pull
.\scripts\build-external-bom-demo.cmd
.\scripts\external-bom-eval.cmd
$env:SOVEREIGN_BOM_DB = "E:\sovereign-ai-repo\data\samples\fan\fan_bom.external.example.db"
.\scripts\ask.cmd "做一台 XF-120 材料费多少钱？"
Remove-Item Env:SOVEREIGN_BOM_DB -ErrorAction SilentlyContinue
.\scripts\eval-all.cmd
```