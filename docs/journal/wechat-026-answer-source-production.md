# 专题稿 · 答案来源 vs 权重（接 025）— 制作清单

**状态：已发布（2026-12-14 · 专题 026，接 025）**

**公众号**：https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg

| 中文标题（拟） | 主权 AI 专题：答案从哪来——私有数据与调整后的权重 |
| 正文 | `026-answer-source-vs-weights-wechat-body.txt` |
| 前篇 | **024** 概念 · **025** 例子（含权重探针） |

## 定性

- **本事**：说清 **ask 路由不判别权重**；用 route / citations / 探针 / eval 做运维判断；与 SQL、RAG、adapter 边界对齐。  
- **不是**：新功能发布；不教 LoRA 训练；不替代 025 操作实录。

## 配图

| 图 | 命令 | 正文位置 | 输出 |
|----|------|----------|------|
| 封面 | `python scripts/render-wechat-026-cover.py`（AI-15 版式 · 1280×720） | 头图 | `wechat-ready-026/cover.jpg` |
| 图1 | `python scripts/render-wechat-026-fig1.py` | **§一**（路径 vs 来源决策图） | `wechat-ready-026/fig1.jpg` |
| 图2 | `python scripts/render-wechat-026-fig2.py` | **§二**（三种来源对照） | `wechat-ready-026/fig2.jpg` |
| 图3 | `python scripts/render-wechat-026-fig3.py` | **§三**（代理信号表） | `wechat-ready-026/fig3.jpg` |

一键：`python scripts/render-wechat-026-cover.py && python scripts/render-wechat-026-fig1.py && python scripts/render-wechat-026-fig2.py && python scripts/render-wechat-026-fig3.py && python scripts/prepare-wechat-images.py 026`

## Deploy（发文前）

清单：**[`026-deploy-verification.md`](026-deploy-verification.md)**  

| 级别 | 内容 |
|------|------|
| **必做** | `git pull` → **`deploy-verify-p1-baseline.cmd`** → **13/13** |
| **建议** | 第三节三问各 `ask` 一次（RAG+引用 / SQL / 探针句无 ZT-） |
| **不必** | 025 全量 walkthrough、027 QLoRA、audit 加深 |

## 发表 checklist

- [x] 正文草稿  
- [x] 封面 `wechat-ready-026/cover.jpg`
- [x] 图1 决策流 `wechat-ready-026/fig1.jpg`（`render-wechat-026-fig1.py`）
- [x] 图2 三来源 `wechat-ready-026/fig2.jpg`（`render-wechat-026-fig2.py`）
- [x] 图3 代理信号 `wechat-ready-026/fig3.jpg`（`render-wechat-026-fig3.py`）  
- [x] Deploy baseline + 三节 ask + after-base **2/2**（`026-deploy-record.md`）  
- [x] 发表、回填 `SERIES-ARTICLE-MAP.md`  
- [ ] 可选：025 已发正文文末补链 026（需后台编辑）  
- [x] 文末链到 **027**（动手 QLoRA；见 `027-p1-qlora-hands-on-wechat-body.txt`）

## 与 P1 能力表

- 衔接 **P1-D 探针** 与未来 **audit/health 加深**（正文 §四 为规划）。