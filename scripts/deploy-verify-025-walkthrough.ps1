# Launcher only (ASCII). Logic: scripts/deploy_verify_025_walkthrough.py
param(
    [switch]$SkipFinalBaseline,
    [switch]$SkipEx5
)

$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { throw "Missing $py" }
$env:PYTHONUTF8 = "1"
$args = @("--log", (Join-Path $root "storage\logs\025-walkthrough-last.txt"))
if ($SkipEx5) { $args += "--skip-ex5" }
if ($SkipFinalBaseline) { $args += "--skip-final-baseline" }
& $py (Join-Path $root "scripts\deploy_verify_025_walkthrough.py") @args
exit $LASTEXITCODE