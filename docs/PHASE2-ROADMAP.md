# Phase 2 roadmap — structured data + unified ask

Phase 2 is **not** “CSV support”. CSV is one **ingest** path into the same SQLite BOM store. The goal: **one `ask` entry**, reliable **SQL for numbers**, **RAG for documents**, regression via **eval-all**.

## Pillars (status)

| Pillar | Status | Notes |
|--------|--------|-------|
| **A. Schema & SQL core** | done | `schema/fan_bom.sql`, read-only queries, XF-120/200 |
| **B. Unified routing** | done + evolving | `[route: rag\|sql]`; mixed 检验+材料费 → SQL when price intent wins (**WeChat 10**) |
| **C. Data ingest** | done | `bom-init` (SQL seed), `bom-import` (sample CSV), `bom-import-private`, `SOVEREIGN_BOM_CSV_DIR` |
| **D. Natural language (SQL)** | done | `sql_nl_format`, `sql-nl-compare`; eval forces template |
| **E. Regression** | done | `eval-all` 7+6 (13 total), `expected_route`, `expected_contains_any` |
| **F. Local UI** | partial | `serve` shows `route`; SQL returns `intent` + `data` in JSON |
| **G. Multi-model / queries** | in progress | list models, XF-200 in eval; more intents as needed |
| **H. Enterprise connectors** | POC | `SOVEREIGN_BOM_DB` read-only SQLite path (**WeChat 14**); ODBC/API later |
| **I. Hybrid / compound answers** | POC | `route: compound` when 同时+doc+price keywords (**WeChat 12**) |

## What we explicitly do *not* do in Phase 2 (yet)

- No cloud LLM for BOM numbers  
- No git push of `data/private/` or `storage/`  
- No replacement of Jenkins/COOP production DB  
- No automatic ERP sync (only manual import or future read-only connector)

## Deploy rhythm (after any Phase 2 change)

```powershell
git pull
# RAG changed:
.\scripts\ingest.cmd --reset   # if data\raw changed
# BOM changed:
.\scripts\bom-import-private.cmd   # or bom-init / bom-import
.\scripts\eval-all.cmd
.\scripts\ask.cmd "<one sql + one rag question>"
```

## WeChat editorial (capability chapters, not one route per article)

See **`docs/journal/SERIES-EDITORIAL.md`**. Summarize **data/rule sovereignty, single ask, local eval**; fold routing POCs (clarify, compound, auto-compound) into **interaction** chapters; **09 + 14** belong under **「价钱数据从哪来」**.

## Series mapping (WeChat)

| Article | Phase 2 focus |
|---------|----------------|
| 07 | Routing, two data sources, eval 7+6 |
| 08 | `sql_nl_format` (presentation, not口径) |
| 09 | Private CSV ingest (subset of pillar C) |
| 10 | Mixed **routing** (检验+材料费), fan eval L6, not compound answer |
| 11 | Local UI/API: `serve`, `intent` + `data` on SQL (pillar F) |
| 12 | Compound answer (pillar I, POC) |
| 13 | Clarify-then-answer when dual-intent ambiguous (WeChat 13) |
| 14 | External read-only BOM SQLite (`SOVEREIGN_BOM_DB`, pillar H POC) |
| 14 supp | Auto compound on `?` split (`SOVEREIGN_AUTO_COMPOUND`, doc only) |
| 15+ | ODBC/API connectors, richer ingest |