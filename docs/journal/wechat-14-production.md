# 主权 AI-14 公众号制作清单（内部）

母稿：`014-formal-corpus.md` · 正文：`014-wechat-body.txt` · 篇序：`SERIES-ARTICLE-MAP.md`（A1）

## 系列决策（已拍板）

| 层级 | 内容 |
|------|------|
| **AI-14 正文** | 外部只读 BOM：`SOVEREIGN_BOM_DB`、health、27.4 vs 26.7 |
| **非主文** | `014-supplement-auto-compound.txt`（问号 AUTO compound，文末提一句） |

## 元信息（拟）

| 项 | 建议 |
|----|------|
| **标题** | 主权 AI-14：价钱的数据主权——只读接进来 |
| **摘要** | 一条 ask，SQL 只读打开外部 fan_bom.sqlite；不进 Git 的真实路径由 Deploy 配置 |

## 发文前

- [ ] Deploy：build-external-bom-demo、external-bom-eval 1/1、eval-all 13/13
- [ ] health 实拍：bom_db_external / bom_read_only
- [x] 正文 `014-wechat-body.txt` 已写满；AUTO 仅附录

## 封面（拟）

主标题 **主权 AI-14**，副标题 **价钱只读接进来**；画面：CSV→storage 与 **外链 .db mode=ro** 对比，勿把问号三岔路当主视觉。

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