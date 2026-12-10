# Copy gitignored Deploy state from a backup repo folder after fresh clone.
# All paths resolved to absolute (Deploy default backup: E:\sovereign-ai-repo-broken).
#
#   cd E:\sovereign-ai-repo
#   .\scripts\deploy-restore-local-data.cmd
#   .\scripts\deploy-restore-local-data.cmd -OldRepo "E:\sovereign-ai-repo-broken"

param(
    [string]$OldRepo = ""
)

$ErrorActionPreference = "Stop"

# Repo root = absolute (from script location, not caller cwd)
$RepoRoot = (Get-Item -LiteralPath (Join-Path $PSScriptRoot "..")).FullName
Set-Location -LiteralPath $RepoRoot

# Deploy layout default
$DefaultBackup = "E:\sovereign-ai-repo-broken"

function Get-AbsoluteDirectory {
    param(
        [string]$Path,
        [string]$RelativeTo = $RepoRoot
    )
    if (-not $Path) { return $null }
    $p = $Path.Trim().Trim('"').Trim("'")
    $candidates = @()
    if ([System.IO.Path]::IsPathRooted($p)) {
        $candidates += $p
    } else {
        $candidates += (Join-Path $RelativeTo $p)
        $parent = Split-Path -Path $RepoRoot -Parent
        if ($parent) { $candidates += (Join-Path $parent $p) }
        $candidates += (Join-Path "E:\" $p)
    }
    foreach ($c in $candidates) {
        if (Test-Path -LiteralPath $c) {
            $item = Get-Item -LiteralPath $c
            if ($item.PSIsContainer) { return $item.FullName }
        }
    }
    return $null
}

function Find-BackupDirectory {
    $exclude = $RepoRoot.TrimEnd("\")
    $tried = [System.Collections.Generic.List[string]]::new()

    foreach ($path in @(
            $DefaultBackup,
            "E:\sovereign-ai-repo-old",
            (Join-Path (Split-Path $RepoRoot -Parent) "sovereign-ai-repo-broken"),
            (Join-Path (Split-Path $RepoRoot -Parent) "sovereign-ai-repo-old")
        )) {
        if (-not $path) { continue }
        $tried.Add($path)
        $abs = Get-AbsoluteDirectory -Path $path
        if ($abs -and $abs.TrimEnd("\") -ne $exclude) { return @{ Found = $abs; Tried = $tried } }
    }

    $parent = Split-Path -Path $RepoRoot -Parent
    if ($parent -and (Test-Path -LiteralPath $parent)) {
        foreach ($dir in Get-ChildItem -LiteralPath $parent -Directory -ErrorAction SilentlyContinue) {
            if ($dir.Name -like "sovereign-ai-repo*") {
                $tried.Add($dir.FullName)
                if ($dir.FullName.TrimEnd("\") -ne $exclude) {
                    return @{ Found = $dir.FullName; Tried = $tried }
                }
            }
        }
    }

    return @{ Found = $null; Tried = $tried }
}

if ($OldRepo) {
    $resolved = Get-AbsoluteDirectory -Path $OldRepo
    if (-not $resolved) {
        Write-Host "OldRepo not found. Resolve attempted from repo root:" -ForegroundColor Red
        Write-Host "  input:   $OldRepo" -ForegroundColor Yellow
        Write-Host "  repo:    $RepoRoot" -ForegroundColor Yellow
        Write-Host "Use an absolute path, e.g.:" -ForegroundColor Cyan
        Write-Host '  .\scripts\deploy-restore-local-data.cmd -OldRepo "E:\sovereign-ai-repo-broken"'
        exit 1
    }
    $OldRepo = $resolved
} else {
    $search = Find-BackupDirectory
    if (-not $search.Found) {
        Write-Host "No backup folder found." -ForegroundColor Red
        Write-Host "Repo (absolute): $RepoRoot" -ForegroundColor Yellow
        Write-Host "Tried:" -ForegroundColor Yellow
        $search.Tried | Select-Object -Unique | ForEach-Object { Write-Host "  $_" }
        Write-Host "Example:" -ForegroundColor Cyan
        Write-Host '  .\scripts\deploy-restore-local-data.cmd -OldRepo "E:\sovereign-ai-repo-broken"'
        exit 1
    }
    $OldRepo = $search.Found
}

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
    $src = [System.IO.Path]::GetFullPath((Join-Path $OldRepo $Relative))
    $dst = [System.IO.Path]::GetFullPath((Join-Path $RepoRoot $Relative))
    if (-not (Test-Path -LiteralPath $src)) {
        Write-Host "  skip (missing): $Relative" -ForegroundColor DarkGray
        return
    }
    $dstParent = Split-Path -Path $dst -Parent
    if ($dstParent -and -not (Test-Path -LiteralPath $dstParent)) {
        New-Item -ItemType Directory -Force -Path $dstParent | Out-Null
    }
    if ($Recurse) {
        if (Test-Path -LiteralPath $dst) {
            Remove-Item -LiteralPath $dst -Recurse -Force
        }
        Copy-Item -LiteralPath $src -Destination $dst -Recurse -Force
    } else {
        Copy-Item -LiteralPath $src -Destination $dst -Force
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