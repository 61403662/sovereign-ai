# 026 · Deploy 实录（发正文前）

**已发布**：2026-12-14 — https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg

**环境**：`E:\sovereign-ai-repo` · **日期**：2026-12-13  

## 门禁 0

`deploy-verify-p1-baseline.cmd` → **exit=0** · **P1 baseline verification PASSED** · **13/13**

| 项 | 值 |
|----|-----|
| chat | `qwen2.5:7b-instruct-q4_K_M` |
| embed | `nomic-embed-text` |
| chroma | 182 chunks · manifest **6** files · stale **none** |
| preflight | 8 checks, 0 warn |

## 三节对照 ask（026 §五）

| 问句 | route | 判读 |
|------|-------|------|
| 每批尺寸抽检至少几件？ | **rag** | 答 5 件 · 引用 `incoming-inspection-sample.md#外观检查` → **来源=索引** |
| 做一台 XF-120 材料费多少钱？ | **sql** | 合计 **26.7 CNY** · 引用 `fan_bom.db` → **来源=库** |
| P1 探针里批号前缀是什么？ | **rag** | 「上下文未包含相关信息」· 引用检验 md（非探针 ZT- 专章）→ **非 adapter 记忆** |

## 探针 after-base（可选）

`p1-weight-rule-probe.ps1 -Phase after-base`（**2026-12-13**，`git pull` 含 L3 问句修复 **6b5d03f+**）：

```text
[PASS] L2: P1 探针里到货批号前缀是什么？
[PASS] L3: P1 探针里未按登记前缀的批号允许入库吗？
2/2 passed — after-base finished.
```

**026 Deploy**：baseline **13/13** + 三节 ask + after-base **2/2** → 可发稿。

**git rev**（探针 **2/2** 时 Deploy 机）：`6b5d03f` — docs(026): deploy checklist + record; fix probe after-base L3 wording