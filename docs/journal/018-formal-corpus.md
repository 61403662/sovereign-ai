# 主权 AI-18 正式语料 · C1 问答留痕

**篇序**：`SERIES-ARTICLE-MAP.md` · **能力 ID**：C1 / S11 · **关联**：14–17 对账习惯、eval 分工

---

## 一、要练的本事

Ask 之后在本机 **追加 jsonl**：**route/intent/ok**，**不存 answer**。可选 env 开关；health 可见 `ask_audit`。

## 二、落点

| 落点 | 行为 |
|------|------|
| `SOVEREIGN_ASK_AUDIT` | `1`/`true`/`on` 开启 |
| `storage/audit/ask.jsonl` | append-only，gitignore |
| `append_ask_audit` | `runner` 每次 ask 后调用 |
| `/health` | `ask_audit: bool` |
| `tests/test_ask_audit.py` | 写盘与字段 |

**不做（本篇）**：把 audit 当 SIEM；记 answer；云端上传日志。

## 三、跟做（Deploy）

```powershell
$env:SOVEREIGN_ASK_AUDIT = "1"
.\scripts\ask.cmd "做一台 XF-120 材料费多少钱？"
# 查看 storage\audit\ask.jsonl
Invoke-RestMethod http://127.0.0.1:8787/health | ConvertTo-Json -Depth 4
```

## 四、公号

| 项 | 内容 |
|----|------|
| **标题** | 主权 AI-18：问答留痕，记路不记答 |
| **图3** | 设计流程（§二主图） |
| **图1** | 五大支柱 14–18 |
| **图4** | health + jsonl 节选（脱敏） |

## 五、发表

- [x] 2026-12-04 https://mp.weixin.qq.com/s/2kiGwSGdChyBAgTCgjZPvg