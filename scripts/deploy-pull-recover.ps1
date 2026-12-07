# Recover git fetch/pull on Deploy when pack transfer dies (curl 18, bad pack header, early EOF).
# Usage:  cd E:\sovereign-ai-repo; .\scripts\deploy-pull-recover.ps1
#         .\scripts\deploy-pull-recover.ps1 -PreferSsh
#         .\scripts\deploy-pull-recover.ps1 -FreshCloneParent E:\

param(
    [switch]$PreferSsh,
    [string]$FreshCloneParent = ""
)

$ErrorActionPreference = "Continue"
$RepoRoot = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $RepoRoot

Write-Host "=== deploy-pull-recover ===" -ForegroundColor Cyan
Write-Host "Repo: $RepoRoot"

function Get-RemoteMainSha {
    $line = git ls-remote origin refs/heads/main 2>$null | Select-Object -First 1
    if (-not $line) { return $null }
    return ($line -split "\s+")[0]
}

$localSha = (git rev-parse HEAD 2>$null)
$remoteSha = Get-RemoteMainSha
Write-Host "`n--- refs ---" -ForegroundColor Yellow
Write-Host "  local  HEAD: $localSha  $(git log -1 --oneline 2>$null)"
Write-Host "  remote main: $remoteSha"
if ($remoteSha -and $localSha -eq $remoteSha) {
    Write-Host "`nAlready at origin/main. Nothing to pull." -ForegroundColor Green
    exit 0
}

function Clear-BadPacks {
    Write-Host "`n--- clear partial packs ---" -ForegroundColor Yellow
    $packDir = Join-Path $RepoRoot ".git\objects\pack"
    if (-not (Test-Path $packDir)) { return }
    Get-ChildItem $packDir -Filter "*.tmp" -ErrorAction SilentlyContinue | Remove-Item -Force
    Get-ChildItem $packDir -Filter "*.keep" -ErrorAction SilentlyContinue | Remove-Item -Force
}

function Set-FetchTuning {
    git config pack.threads 1
    git config http.version HTTP/1.1
    git config http.postBuffer 524288000
    git config core.compression 9
}

function Try-Fetch {
    param([string]$Label, [scriptblock]$FetchCmd)
    Write-Host "`n--- try: $Label ---" -ForegroundColor Green
    & $FetchCmd
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  failed (exit $LASTEXITCODE)" -ForegroundColor DarkYellow
        Clear-BadPacks
        return $false
    }
    git merge origin/main 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  merge failed (exit $LASTEXITCODE)" -ForegroundColor DarkYellow
        return $false
    }
    $after = git rev-parse HEAD
    if ($remoteSha -and $after -eq $remoteSha) {
        Write-Host "`nOK at origin/main: $(git log -1 --oneline)" -ForegroundColor Green
        return $true
    }
    if ($remoteSha -and $after -ne $remoteSha) {
        Write-Host "  merged but HEAD $after != remote $remoteSha (check conflicts)" -ForegroundColor Yellow
    }
    return $true
}

Clear-BadPacks
Set-FetchTuning

$sshUrl = "git@github.com:61403662/sovereign-ai.git"
$httpsUrl = "https://github.com/61403662/sovereign-ai.git"
$url = git remote get-url origin 2>$null

if ($PreferSsh -or $url -match "^git@") {
    git remote set-url origin $sshUrl
    if (Try-Fetch "SSH shallow fetch" { git fetch --depth=1 origin main }) { exit 0 }
}

git remote set-url origin $httpsUrl

# HTTPS without per-URL proxy (Clash TUN / system proxy may still reach GitHub)
$savedGithubProxy = git config --global --get "https.https://github.com.proxy" 2>$null
if ($savedGithubProxy) {
    Write-Host "`n--- unset https.https://github.com.proxy (was $savedGithubProxy) for this session ---" -ForegroundColor Yellow
    git config --global --unset "https.https://github.com.proxy" 2>$null
}

if (Try-Fetch "HTTPS shallow fetch (no github.com proxy key)" { git fetch --depth=1 origin main }) {
    if ($savedGithubProxy) {
        git config --global "https.https://github.com.proxy" $savedGithubProxy
    }
    exit 0
}

# Restore proxy and try with explicit HTTP proxy
if ($savedGithubProxy) {
    git config --global "https.https://github.com.proxy" $savedGithubProxy
    if (Try-Fetch "HTTPS + github.com proxy $savedGithubProxy" { git fetch --depth=1 origin main }) { exit 0 }
}

# SOCKS5 (Clash often 7891)
foreach ($socks in @("socks5://127.0.0.1:7891", "socks5h://127.0.0.1:7891")) {
    git config --global "https.https://github.com.proxy" $socks
    if (Try-Fetch "HTTPS + $socks" { git fetch --depth=1 origin main }) { exit 0 }
}

git remote set-url origin $sshUrl
if (Try-Fetch "SSH shallow fetch (fallback)" { git fetch --depth=1 origin main }) { exit 0 }

Write-Host "`n=== all git fetch strategies failed ===" -ForegroundColor Red
Write-Host @"

Next (pick one):

1) Fresh shallow clone (keeps this folder as backup):
   cd E:\
   git clone --depth 1 $httpsUrl sovereign-ai-repo-new
   Copy-Item -Recurse -Force $RepoRoot\data\raw, $RepoRoot\storage, $RepoRoot\config\models.yaml -Destination sovereign-ai-repo-new\ -ErrorAction SilentlyContinue
   # use sovereign-ai-repo-new; copy .venv or recreate

2) ZIP (no git pack):
   curl.exe -fL -o `$env:TEMP\sovereign-main.zip $httpsUrl/archive/refs/heads/main.zip
   Expand-Archive -Force `$env:TEMP\sovereign-main.zip `$env:TEMP\sovereign-zip
   # copy changed files from sovereign-ai-main\ into repo

3) Assets only:
   .\scripts\deploy-sync-wechat-assets.ps1

4) Clash: DIRECT or stable node for github.com + codeload.github.com; retry this script.

"@ -ForegroundColor Cyan

if ($FreshCloneParent) {
    $parent = $FreshCloneParent.TrimEnd("\")
    $target = Join-Path $parent "sovereign-ai-repo-new"
    Write-Host "FreshCloneParent set -> would clone to $target (not auto-run; run git clone manually)." -ForegroundColor Yellow
}

exit 1