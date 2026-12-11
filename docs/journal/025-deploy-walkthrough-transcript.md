# 025 · deploy-verify-025-walkthrough 实录（Deploy 粘贴区）

在 **E:\sovereign-ai-repo** 运行：

```powershell
mkdir storage\logs -Force
.\scripts\deploy-verify-025-walkthrough.ps1 *> storage\logs\025-walkthrough-last.txt
git log -1 --oneline
```

通过后，把日志里 **EX1～EX5 + 末尾 baseline** 各截 3～10 行贴到下方（发 025 时可删敏感 plan 路径，保留 incoming-inspection / 探针文件名即可）。

---

## EX1 re-ingest

```text
（粘贴 stale、ask 6 件、恢复 5 件）
```

## EX2 rag_max_distance

```text
（粘贴 rag_probe 距离、SOVEREIGN_RAG_MAX_DISTANCE、火星 ask、qa 7/7）
```

## EX3 SQL

```text
（粘贴 [route: sql]、fan 6/6）
```

## EX4 sql_nl_format

```text
（粘贴润色 ask 片段、eval-all 13/13）
```

## EX5 probe A/B

```text
（粘贴 with-doc 2/2、after-base 2/2）
```

## 收尾 baseline

```text
（粘贴 13/13）
```

---

**日期**：  
**git rev**：  
**备注**（例 5C 若未做，写「adapter 待训」）：