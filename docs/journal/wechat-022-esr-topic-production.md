# 专题稿 · ESR 推文与主权 AI — 制作清单

**状态：已发布（2026-12-08）**

**链接**：https://mp.weixin.qq.com/s/hpya8vfnZUDteoMTUwwFig

| 标题（拟） | 开放权重与本机 AI - 从产业链看「黄仁勋国会听证」 |
| 正文 | `022-topic-esr-open-ai-wechat-body.txt` |

## 发文注意

- 定性：**读书笔记 + 路线对照**，非新闻报道；文末保留 **原文链接**。
- **勿** 转载推文中粗俗、人身、政斗长段；已在本稿删减。
- 敏感平台措辞：用 **「开放权重 / 本机部署 / 订阅锁定」**，少写未证实 Proper noun 纠纷。
- 无需新代码验收；可选配 **AI-15 Ollama** 或 **AI-21 地图** 旧图复用。

## 配图

| 图 | 文件 | 段落 |
|----|------|------|
| 图1 | `wechat-ready-022/fig1.jpg` | §二 对照表（源图 `sovereign-ai-022-fig-table.jpg`） |
| 封面 | `wechat-ready-022/cover.jpg` | **Wikimedia 听证图** + 叠字（见 `assets/source/README-wikimedia-hearing-photo.md`） |

### 头图与平台「原文链接」

- 上传文件名用仓库内 **`cover.jpg`**，**勿**用含 `jensen-huang` 的本地文件名（易触发「外链图未关联本篇」类提示）。
- 编辑器 **摘要/头图说明**（或正文「头图说明」段）写清：**本篇读书笔记** + **X 原帖** `https://x.com/esrtweet/status/2129681978777600207` + **Commons 图源**（文件页链接与摄影师署名）。
- 封面叠字已标明 **读书笔记 / 文末原帖链接**，与标题一致。

### 封面制作步骤

1. 从 **Wikimedia Commons** 下载听证现场图 → `assets/source/jensen-huang-senate-2026.jpg`（或 cropped 版）。  
2. `python scripts/render-wechat-022-cover-overlay.py`  
3. `python scripts/prepare-wechat-images.py 022`  
4. 文末 **署名摄影师 / CC 许可**（以 Commons 文件页为准）。

**Deploy 路径**：`E:\sovereign-ai-repo\assets\wechat-ready-022\fig1.jpg`

## 发布后

- [x] 链接记入本文件
- [x] `SERIES-ARTICLE-MAP.md` §二「已发专题」