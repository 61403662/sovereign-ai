# Copy gitignored Deploy state from a backup repo folder after fresh clone.
# Usage (repo root):
#   .\scripts\deploy-restore-local-data.cmd
#   .\scripts\deploy-restore-local-data.cmd -OldRepo E:\sovereign-ai-repo-broken

param(
    [string]$OldRepo = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = if ($PSScriptRoot) { (Resolve-Path (Join-Path $PSScriptRoot "..")).Path } else { (Get-Location).Path }
Set-Location $RepoRoot

if (-not $OldRepo) {
    $parent = Split-Path $RepoRoot -Parent
    foreach ($name in @("sovereign-ai-repo-broken", "sovereign-ai-repo-old", "sovereign-ai-repo.bak")) {
        $candidate = Join-Path $parent $name
        if (Test-Path $candidate) {
            $OldRepo = $candidate
            break
        }
    }
}

if (-not $OldRepo -or -not (Test-Path $OldRepo)) {
    Write-Host "No backup folder found. Pass -OldRepo E:\sovereign-ai-repo-broken" -ForegroundColor Red
    exit 1
}

$OldRepo = (Resolve-Path $OldRepo).Path
if ($OldRepo.TrimEnd("\") -eq $RepoRoot.TrimEnd("\")) {
    Write-Host "OldRepo must not be the same as the current repo." -ForegroundColor Red
    exit 1
}

Write-Host "=== deploy-restore-local-data ===" -ForegroundColor Cyan
Write-Host "  from: $OldRepo"
Write-Host "  to:   $RepoRoot"

function Copy-IfExists {
    param(
        [string]$Relative,
        [switch]$Recurse
    )
    $src = Join-Path $OldRepo $Relative
    $dst = Join-Path $RepoRoot $Relative
    if (-not (Test-Path $src)) {
        Write-Host "  skip (missing): $Relative" -ForegroundColor DarkGray
        return
    }
    $dstParent = Split-Path $dst -Parent
    if ($dstParent -and -not (Test-Path $dstParent)) {
        New-Item -ItemType Directory -Force -Path $dstParent | Out-Null
    }
    if ($Recurse) {
        if (Test-Path $dst) {
            Remove-Item -Recurse -Force $dst
        }
        Copy-Item -Recurse -Force $src $dst
    } else {
        Copy-Item -Force $src $dst
    }
    Write-Host "  copied: $Relative" -ForegroundColor Green
}

Copy-IfExists "config\models.yaml"
Copy-IfExists "config\rag.yaml"
Copy-IfExists "data\raw" -Recurse
Copy-IfExists "data\private" -Recurse
Copy-IfExists "storage" -Recurse
Copy-IfExists ".venv" -Recurse
Copy-IfExists ".env"

Write-Host "`nDone. Optional checks:" -ForegroundColor Cyan
Write-Host "  .\scripts\health.cmd"
Write-Host "  .\scripts\deploy-verify-p1-baseline.cmd"
exit 0