# Deploy runbook (Windows)

Operations on the **deploy** machine. Code syncs from GitHub only—never push private `data/` to the remote.

## One-time layout

| Path | Purpose |
|------|---------|
| `E:\ollama\models` | Ollama weights (`OLLAMA_MODELS` user env) |
| `E:\sovereign-ai-repo\` | Git clone of this repo |
| `E:\sovereign-ai-repo\data\raw\` | Private documents (gitignored) |
| `E:\sovereign-ai-repo\storage\chroma\` | Vector index (gitignored) |
| `E:\sovereign-ai-repo\config\models.yaml` | Local config (copy from `models.example.yaml`) |

## Sovereign capability backlog

Unpracticed vs done: **`docs/SOVEREIGN-CAPABILITIES.md`**. Prefer capability chapters over one-off routing articles (`docs/journal/SERIES-EDITORIAL.md`).

## Update code (`deploy-pull`)

PowerShell:

```powershell
cd E:\sovereign-ai-repo
.\scripts\deploy-pull.cmd
```

Or `git pull` if scripts are not updated yet.

**Deploy:** use **SSH** only for Git (`git@github.com:61403662/sovereign-ai.git`). Avoid `https://` clone/pull on this machine (often `Connection reset` / bad packs).

After a **fresh SSH clone**, restore gitignored local state from the renamed backup folder:

```powershell
cd E:\sovereign-ai-repo
git pull
.\scripts\deploy-restore-local-data.cmd
# explicit absolute path (recommended if auto-detect fails):
.\scripts\deploy-restore-local-data.cmd -OldRepo "E:\sovereign-ai-repo-broken"
```

Copies if present: `config\models.yaml`, `config\rag.yaml`, `data\raw`, `data\private`, `storage`, `.venv`, `.env`.

If `.ps1` is blocked (**禁止运行脚本** / ExecutionPolicy), use the `.cmd` wrappers above (they call PowerShell with `-ExecutionPolicy Bypass` for that process only). Alternatively:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\deploy-git-doctor.ps1
```

## Git pull fails (Deploy · Windows)

### Pack / fetch dies mid-transfer (`curl 18`, `bad pack header`, `unpack-objects failed`)

**Typical:** `git ls-remote` works; `git fetch` / `git pull` dies while **Receiving objects** or **unpack-objects**.  
Often **Clash HTTP proxy (7890)** or **TUN** cutting long `git-upload-pack` streams—not SSH keys.

**First run (repo root):**

```powershell
cd E:\sovereign-ai-repo
.\scripts\deploy-pull-recover.cmd -PreferSsh
```

The script: clears partial `.git\objects\pack\*.tmp`, sets `pack.threads=1` + `HTTP/1.1`, tries **SSH shallow fetch**, then HTTPS with/without `https.https://github.com.proxy`, then **socks5://127.0.0.1:7891**.

If all strategies fail → **fresh shallow clone** (keep old tree as backup):

```powershell
cd E:\
git clone --depth 1 https://github.com/61403662/sovereign-ai.git sovereign-ai-repo-new
# copy from old repo: data\raw, storage\, config\models.yaml, .venv (optional)
```

Or download **ZIP** (no git pack): `https://github.com/61403662/sovereign-ai/archive/refs/heads/main.zip`

Code-only emergency without full pull: `.\scripts\deploy-sync-wechat-assets.ps1` (raw JPEGs + body).

---

**Symptom:** `Test-NetConnection github.com -Port 443` → `TcpTestSucceeded : True`, but `git pull` → `Failed to connect to github.com port 443 after 21000ms`.  
TCP is fine; **Git’s HTTPS (libcurl)** is failing—often proxy leftovers, HTTP/2, or SSL stack—not “GitHub down”.

### Step A — Doctor + safe HTTPS fixes

```powershell
cd E:\sovereign-ai-repo
.\scripts\deploy-git-doctor.cmd          # read-only checks
.\scripts\deploy-git-doctor.cmd -ApplyFixes   # unset proxy, HTTP/1.1, schannel, then pull
```

Manual equivalent:

```powershell
git config --global --unset http.proxy
git config --global --unset https.proxy
git config --local --unset http.proxy
git config --local --unset https.proxy
Remove-Item Env:HTTP_PROXY, Env:HTTPS_PROXY, Env:ALL_PROXY -ErrorAction SilentlyContinue
git config --global http.version HTTP/1.1
git config --global http.sslBackend schannel
git pull
```

Inspect **system** proxy (Admin PowerShell if needed):

```powershell
git config --list --show-origin | findstr /i proxy
git config --system --unset http.proxy
git config --system --unset https.proxy
```

If **Clash/V2Ray is running** and browser needs proxy, set Git to the **current** local port instead of unset:

```powershell
git config --global https.proxy http://127.0.0.1:7890
git config --global http.proxy http://127.0.0.1:7890
```

### Step B — Use SSH (often most stable on Deploy)

One-time on Deploy:

```powershell
ssh-keygen -t ed25519 -f $env:USERPROFILE\.ssh\id_ed25519_github -N '""'
Get-Content $env:USERPROFILE\.ssh\id_ed25519_github.pub
```

Add the public key in GitHub → **Settings → SSH and GPG keys → New SSH key**.

```powershell
ssh -T git@github.com
cd E:\sovereign-ai-repo
git remote set-url origin git@github.com:61403662/sovereign-ai.git
git pull
```

**Verify SSH remote (after `git remote set-url`):**

```powershell
cd E:\sovereign-ai-repo
git remote -v
# origin  git@github.com:61403662/sovereign-ai.git (fetch/push)
git pull
git log -1 --oneline
```

### Step C — Emergency sync without Git on Deploy

When HTTPS/SSH both blocked temporarily, pull on **WSL Dev** and copy into the Deploy tree (`data\raw` and `storage\` are untouched):

```bash
cd ~/sovereign-ai && git pull
rsync -a --exclude data/raw --exclude storage/chroma \
  ~/sovereign-ai/ /mnt/e/sovereign-ai-repo/
```

Or copy only what changed, e.g. `sovereign_ai/ask/runner.py`.

### Step D — More detail for support

```powershell
$env:GIT_CURL_VERBOSE=1
git pull 2>&1 | Select-Object -Last 25
```

## Phase 1 — Python venv (one-time)

1. Install [Python **3.12** (64-bit)](https://www.python.org/downloads/windows/) (check **Add python.exe to PATH**).  
   **Avoid 3.13+ on Deploy** for now: `chromadb` / `numpy` may try to compile from source without Visual Studio.
2. From repo root:

```powershell
cd E:\sovereign-ai-repo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -r requirements.txt
pip install -e .
```

If `pip install -r requirements.txt` fails on **numpy** / **Meson** / **VS compiler**, your Python is too new (e.g. 3.15) or pip is building from source. Either install **Python 3.12** and recreate `.venv`, or (3.12 venv only) preinstall wheels:

```powershell
.\.venv\Scripts\python.exe -m pip install --only-binary :all: numpy httpx PyYAML
.\.venv\Scripts\python.exe -m pip install --only-binary :all: "chromadb>=0.5.23,<0.6"
.\.venv\Scripts\python.exe -m pip install -e .
```

3. Verify: `python -m sovereign_ai.ingest --help`

## Phase 1 — Sample RAG workflow

Copy the public sample into private raw (or add your own `.md`):

```powershell
copy data\samples\incoming-inspection-sample.md data\raw\
```

Ingest strips a leading YAML `---` frontmatter (Cursor `.plan.md` todos) before chunking so body headings are retrieved, not metadata. Each chunk prefixes the document/section title in the indexed text so natural-language questions hit the right section.

Ingest (build vectors; use `--reset` to rebuild collection):

```powershell
.\scripts\ingest.cmd --reset
```

After editing or removing files under `data\raw`, upsert alone leaves stale chunks. **Sovereign corpus sync:**

```powershell
.\scripts\ingest.cmd --prune
```

After a successful ingest, **`storage/ingest_manifest.json`** records each `data/raw` md path, mtime, and chunk count (gitignored). Read-only check:

```powershell
.\scripts\ingest-status.cmd
.\.venv\Scripts\python.exe -m sovereign_ai.ingest --status --json
```

If you edit an md without re-ingesting, `--status` lists **`stale_on_disk`**. `/health` includes `ingest_manifest*` when the file exists.

## RAG honest reject (AI-17)

When `SOVEREIGN_RAG_MAX_DISTANCE` or `config/rag.yaml` `rag_max_distance` is set, top-1 reranked distance above the cap returns **上下文未包含相关信息。** without calling chat (`rag_rejected: true`).

Tune on Deploy:

```powershell
.\scripts\rag-distance-probe.cmd "火星上风机检验标准是什么？"
.\scripts\rag-distance-probe.cmd "每批尺寸抽检至少几件？"
$env:SOVEREIGN_RAG_MAX_DISTANCE = "0.38"
.\scripts\rag-honesty-eval.cmd
Remove-Item Env:SOVEREIGN_RAG_MAX_DISTANCE -ErrorAction SilentlyContinue
.\scripts\eval-all.cmd
```

Default `rag_max_distance: null` keeps eval-all unchanged until you opt in.

Optional **local ask audit** (append-only `storage\audit\ask.jsonl`, gitignored; no answers stored):

```powershell
$env:SOVEREIGN_ASK_AUDIT = "1"
.\scripts\ask.cmd "做一台 XF-120 材料费多少钱？"
```

`/health` reports `ask_audit: true` when enabled.

On Deploy PowerShell, read the log with UTF-8 (default `Get-Content` may show garbled Chinese):

```powershell
Get-Content .\storage\audit\ask.jsonl -Tail 5 -Encoding utf8
```

If ExecutionPolicy blocks `.ps1`, use `.cmd` wrappers (same as `deploy-pull.cmd`).

Ask lightly re-ranks hits when the question mentions 后端/前端/测试 (maps to `Backend Plan`, etc.). Must show **引用来源** at end; default `cite_k: 1` — only top hit after re-rank, same file as rank-1:


```powershell
.\scripts\ask.ps1 "每批尺寸抽检至少几件？"
```

Expect an answer citing `data/raw/incoming-inspection-sample.md` and section headings.

## Health snapshot (AI-20 / C3)

Same JSON as `GET /health` when serve is running; use CLI when serve is off:

```powershell
.\scripts\sovereign-health.cmd
```

Includes **`models_config_file`**, **`rag_config_file`**, **`chroma_persist_dir`**, BOM paths, manifest, Ollama, RAG reject, and env flags. See `docs/config/README.md`.

After editing `config/models.yaml`, `config/rag.yaml`, or `SOVEREIGN_*` env vars, run health then `sovereign-preflight.cmd` or `ask`.

## Preflight (AI-19 / C2)

New machine, after `git pull`, or before debugging — one command to see what is missing (config, BOM DB, Chroma, Ollama models). Does **not** replace `eval-all`.

```powershell
.\scripts\sovereign-preflight.cmd
```

Exit **0** when no `[FAIL]` lines. `[WARN]` on missing `ingest_manifest` is OK if you plan to run `ingest` next.

## P1 fine-tune baseline (专题 024)

Before discussing LoRA/QLoRA (or before publishing **024**), run the **pre–fine-tune** gate on Deploy — same chain the article describes:

```powershell
.\scripts\deploy-verify-p1-baseline.cmd
```

Runs **preflight → health → ingest-status → eval-all**. Quick config-only pass: `.\scripts\deploy-verify-p1-baseline.ps1 -SkipEval`. After any future adapter training, re-run the full command and compare **eval-all** with this baseline.

**025 Deploy walkthrough** (examples 1–5 + compute notes): [`docs/journal/025-deploy-verification.md`](journal/025-deploy-verification.md). One-shot on Deploy: `.\scripts\deploy-verify-025-walkthrough.cmd`

**Weight-rule probe** (train a fictional rule → remove md → see if adapter still answers): protocol in [`docs/journal/P1-weight-rule-probe.md`](journal/P1-weight-rule-probe.md). Staged eval only — **not** in `eval-all`:

```powershell
.\scripts\p1-weight-rule-probe.ps1 -Phase with-doc      # md in data/raw + ingest
.\scripts\p1-weight-rule-probe.ps1 -Phase after-base    # md removed + prune, base model
.\scripts\p1-weight-rule-probe.ps1 -Phase after-adapter # same index, adapter model
```

**027 QLoRA hands-on** (train adapter → Ollama tag → phase C): [`docs/journal/027-qlora-train-runbook.md`](journal/027-qlora-train-runbook.md). Fill [`027-qlora-walkthrough-transcript.md`](journal/027-qlora-walkthrough-transcript.md) before publishing article **027**.

## Phase 2 — Fan BOM (SQLite)

Full pillar list: [`docs/PHASE2-ROADMAP.md`](PHASE2-ROADMAP.md) (CSV is ingest only, not a third ask route).

Fictional schema in `schema/fan_bom.sql`; sample seed in `data/samples/fan/seed.example.sql`. DB lives at `storage/sqlite/fan_bom.db` (gitignored).

One-time (SQL seed **or** CSV — same fictional data):

```powershell
.\scripts\bom-init.cmd
# alternate: .\scripts\bom-import.cmd
```

CSV samples live in `data/samples/fan/csv/`. Real exports: same five filenames under `data/private/fan/csv/` (gitignored) → `.\scripts\bom-import-private.cmd` (add `--reset` via ps1 args if needed). Override dir: `$env:SOVEREIGN_BOM_CSV_DIR="D:\path\to\csv"`. Import validates CSV headers before insert.

Try SQL-side answers (no LLM; numbers from DB):

```powershell
.\.venv\Scripts\python.exe -m sovereign_ai.ask "扇叶划痕能否让步接收？"
.\.venv\Scripts\python.exe -m sovereign_ai.bom "XF-120 的 BOM 有哪些料？"
.\.venv\Scripts\python.exe -m sovereign_ai.bom "做一台 XF-120 材料费多少钱？"
```

**Unified `ask`:** `python -m sovereign_ai.ask` and `serve` now auto-route BOM/价格/供应商类问题到 SQLite，其余走 RAG. CLI prints `[route: sql]` or `[route: rag]`. Direct BOM debugging: `python -m sovereign_ai.bom "…"`.

**SQL 自然语言：** `config/rag.yaml` → `sql_nl_format: true` 时，统一 `ask` 的 SQL 答案经 Ollama **润色**（数字仍以 DB 为准，失败回退模板）。默认 **false**，便于 eval 与 07 模板一致。截图对比：`.\scripts\sql-nl-compare.cmd "做一台 XF-120 材料费多少钱？"`；临时：`$env:SOVEREIGN_SQL_NL_FORMAT="1"`。

**Eval 双轨：** `.\scripts\eval-all.cmd` 或 `python -m sovereign_ai.eval --all` — `qa.sample.jsonl` + `fan_qa.example.jsonl`（含 `route: sql` 校验）。跑 eval 时强制 **SQL 模板答**（无视 `sql_nl_format: true`），避免口语丢 `CNY`/料号导致误报。

### Regression (`eval/qa.sample.jsonl`)

After ingest, run fixed questions (requires Ollama + populated chroma):

```powershell
.\scripts\eval.ps1
# or: .\.venv\Scripts\python.exe -m sovereign_ai.eval
```

Custom file:

```powershell
.\.venv\Scripts\python.exe -m sovereign_ai.eval eval\qa.example.jsonl
```

Each JSONL line: `question`, optional `expected_contains` (all must appear in answer), optional `expected_source` (substring match on citation `source`). Exit code **1** if any case fails—suitable before a journal screenshot or after changing rerank/ingest.

## Ollama boundary (AI-15)

`/health` includes `ollama_base_url`, `ollama_chat_model`, `ollama_embed_model`, `ollama_local_only`, `ollama_local_ok`, and `rag_collection`.

Optional strict loopback (blocks ask/ingest before HTTP):

```powershell
$env:SOVEREIGN_OLLAMA_LOCAL_ONLY = "1"
.\scripts\ollama-boundary-check.cmd
```

If `models.yaml` points at a non-loopback host while `OLLAMA_LOCAL_ONLY=1`, health returns `ok: false` and CLI ask fails with a clear config error.

## Ollama smoke

```powershell
ollama list
curl http://127.0.0.1:11434
```

Chat:

```powershell
ollama run qwen2.5:7b-instruct-q4_K_M
```

Embed API (vectors, not chat):

```powershell
curl http://127.0.0.1:11434/api/embeddings -d "{\"model\":\"nomic-embed-text\",\"prompt\":\"hello\"}"
```

## Models config

If `config\models.yaml` is missing:

```powershell
copy config\models.example.yaml config\models.yaml
```

Edit only when changing tags or `ollama_base_url`.

## Security

- Keep Ollama on **127.0.0.1** unless you knowingly expose LAN for debugging.
- Back up `data/` and `storage/` locally; they are not on GitHub.

## SSH — GitHub from Deploy (summary)

| Step | Action |
|------|--------|
| 1 | `ssh-keygen -t ed25519 -f %USERPROFILE%\.ssh\id_ed25519_github` (empty passphrase ok on single-user Deploy) |
| 2 | Copy `.pub` → GitHub **Settings → SSH and GPG keys** |
| 3 | `ssh -T git@github.com` (first time: type `yes`) |
| 4 | `git remote set-url origin git@github.com:61403662/sovereign-ai.git` |
| 5 | `git pull` |

HTTPS doctor (`.cmd`) remains valid; SSH is optional but often more stable than HTTPS 443.

## SSH — Windows OpenSSH Server (WSL → Deploy)

Use when you want to **remote `pull` / `ask` from WSL** without sitting at the Deploy PC.

**One-time on Deploy (Admin PowerShell):**

```powershell
Get-WindowsCapability -Online | Where-Object Name -like "OpenSSH.Server*"
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic
# Firewall: allow TCP 22 for Private network if prompted
```

**One-time on WSL** (`~/.ssh/config` — copy from `docs/ssh-wsl-config.example`, edit `HostName` / `User`):

```sshconfig
Host deploy
  HostName 192.168.x.x
  User YourWindowsUser
```

**Remote ask (example):**

```bash
ssh deploy 'cd /d E:\sovereign-ai-repo && .\.venv\Scripts\python.exe -m sovereign_ai.ask "你的问题"'
```

`git pull` over SSH to **GitHub** is separate from logging into **Deploy**; both use SSH keys but different hosts (`github.com` vs your LAN IP).

## Local ask UI (`127.0.0.1` only)

For **06** browser Q&A on Deploy (no public internet). Requires Ollama + indexed chroma.

```powershell
cd E:\sovereign-ai-repo
git pull
```

If **`ingest` / `ask` already work**, do **not** reinstall chromadb. `ingest.cmd` skips `pip` when `import chromadb` succeeds (avoids MSVC / `chroma-hnswlib` build). Only add HTTP deps when needed:

```powershell
.\.venv\Scripts\python.exe -m pip install "fastapi>=0.115.0" "uvicorn[standard]>=0.32.0"
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\scripts\serve.cmd
```

Fresh venv only: use Python **3.12**, then `pip install -r requirements.txt`, `pip install -e .`, then the two `fastapi`/`uvicorn` lines above—not `pip install -e ".[serve]"` on Windows unless you have **Build Tools**.

```powershell
.\scripts\serve.cmd
```

Open `http://127.0.0.1:8787`. **Do not** bind `0.0.0.0` without a deliberate LAN policy.

**From WSL (notebook) via tunnel** (after `Host deploy` works):

```bash
ssh -N -L 8787:127.0.0.1:8787 deploy
# Another terminal or browser on WSL: http://127.0.0.1:8787
```

Start `python -m sovereign_ai.serve` on Deploy first.

### Serve page loads but “提问” fails

1. **Leave the `serve.cmd` window open** while using the browser; closing it kills the API.
2. URL must be **`http://127.0.0.1:8787/`** (same host as uvicorn), not a saved HTML file or IDE preview on another port.
3. On Deploy, confirm CLI still works:

```powershell
.\.venv\Scripts\python.exe -m sovereign_ai.ask "测试"
ollama list
```

4. Test API directly:

```powershell
curl http://127.0.0.1:8787/health
curl -X POST http://127.0.0.1:8787/api/ask -H "Content-Type: application/json" -d "{\"question\":\"测试\"}"
```

5. After `git pull`, restart `serve.cmd` (static `index.html` is read from disk on each full page load).

6. Log shows **`500` for `http://127.0.0.1:11434/api/chat`** — serve is fine; **Ollama chat** failed (VRAM, model missing, or Ollama stuck). Fix Ollama first:

```powershell
ollama list
ollama ps
curl http://127.0.0.1:11434/api/tags
ollama run qwen2.5:7b-instruct-q4_K_M
# then retry CLI ask; restart Ollama app if 500 persists
```

## Deploy acceptance checklist (after `git pull`)

- [ ] `git status` clean (except untracked `models.yaml`, `data/raw`, `storage`)
- [ ] `pip install -r requirements.txt` if requirements changed
- [ ] `.\scripts\ingest.ps1 --reset` succeeds
- [ ] `.\scripts\ask.ps1` returns answer + 引用来源 for a sample question
