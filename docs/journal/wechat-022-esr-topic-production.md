# 专题稿 · ESR 推文与主权 AI — 制作清单

**状态：待发（专题，非 AI-22 主编号）**

| 标题（拟） | 开放权重与本机 AI——从一条产业观察看「主权」 |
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
| 封面 | `wechat-ready-022/cover.jpg` | **真实听证公开图** + 叠字（见 `assets/source/README-wikimedia-hearing-photo.md`） |

### 封面制作步骤

1. 从 **Wikimedia Commons** 下载听证现场图 → `assets/source/jensen-huang-senate-2026.jpg`（或 cropped 版）。  
2. `python scripts/render-wechat-022-cover-overlay.py`  
3. `python scripts/prepare-wechat-images.py 022`  
4. 文末 **署名摄影师 / CC 许可**（以 Commons 文件页为准）。

**Deploy 路径**：`E:\sovereign-ai-repo\assets\wechat-ready-022\fig1.jpg`

## 发布后

- [ ] 链接记入本文件
- [ ] 可选：在 `SERIES-ARTICLE-MAP.md` §二 加一行「已发专题」