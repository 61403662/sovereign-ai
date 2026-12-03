# 主权 AI 公众号 · 能力实践 ↔ 篇序（14 起）

**约定**（2025-11 定）：**每实践一个技术要点（A/B/C 表中的一行）= 一篇公众号**。  
07–13 已发，不返工。顺序见 `docs/SOVEREIGN-CAPABILITIES.md` 第三节。

| 篇 | 实践 ID | 拟标题 | 状态 |
|----|---------|--------|------|
| **AI-14** | A1 | 接入外部 DB | **已发布** |
| **AI-15** | A2 | 问答连的是哪台 Ollama | **已发布** |
| **AI-16** | A3 | 哪些文件(md)进了向量库 | **已发布** |
| **AI-17** | A4 | 检索不够就拒答 | **已发布** https://mp.weixin.qq.com/s/NViQfgujtUiMtEofBsQjqg |
| **AI-18** | B1+B2（合并候选） | BOM 快照进本机 + 新鲜度/核对（fetch 脚本 + eval/health 齐备再发） | **推迟**；与 14 重叠大，无新产物不单列 |
| **AI-19** | B2 | （若 B1 未合并则保留）快照新鲜度 | 并入 18 或推迟 |
| **AI-20** | B3 | 多快照本机对比（可选） | 待定 |
| **AI-21** | C1 | 问答留痕再进一步（审计字段） | 待实践；S11 已部分做 |
| **AI-22** | C2 | 本机一键体检 preflight | 待实践 |
| **AI-23** | C3 | 配置即边界——health 看见什么 | 待实践；可与 A2 合并若篇幅短 |

**流程（每篇固定）**

1. 实现 + eval / runbook  
2. Deploy 你验收  
3. 写满 `0xx-wechat-body.txt` + 制作清单  
4. 发表后在 `SOVEREIGN-CAPABILITIES.md` 把 ID 标为已实践  

**不单列成篇**

- `SOVEREIGN_AUTO_COMPOUND` → `014-supplement-auto-compound.txt`，挂在 14 文末 ≤200 字  
-  clarify/compound 细节 → 已由 12/13 承担  
- **BOM 共享盘 → 本机拷贝 + `SOVEREIGN_BOM_DB`**：14 正文与边界已够；自动化 fetch 优先 runbook/附录，不预告必发 18  

**编辑原则**：见 `SERIES-EDITORIAL.md`（写 **本事**，不写路由大全）。