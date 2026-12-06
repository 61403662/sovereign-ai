# Download WeChat JPEGs (and optional body) from GitHub raw — no git fetch/pack.
# Use when git pull fails with curl 18 / bad pack header on Deploy.
# Usage:  cd E:\sovereign-ai-repo; .\scripts\deploy-sync-wechat-assets.ps1
#         .\scripts\deploy-sync-wechat-assets.ps1 -Episode 20 -IncludeBody

param(
    [string]$Branch = "main",
    [string]$Repo = "61403662/sovereign-ai",
    [int]$Episode = 20,
    [switch]$IncludeBody
)

$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root

$base = "https://raw.githubusercontent.com/$Repo/$Branch"
$dest = Join-Path $root "assets" ("wechat-ready-{0:D2}" -f $Episode)
New-Item -ItemType Directory -Force -Path $dest | Out-Null

$files = @("cover.jpg", "fig1.jpg", "fig2.jpg", "fig3.jpg")
foreach ($f in $files) {
    $url = "$base/assets/wechat-ready-$Episode/$f"
    $out = Join-Path $dest $f
    Write-Host "GET $url"
    & curl.exe -fSL --retry 3 --retry-delay 2 -o $out $url
    if (-not (Test-Path $out) -or (Get-Item $out).Length -lt 1000) {
        throw "Download failed or file too small: $f"
    }
    Write-Host "  -> $out ($((Get-Item $out).Length) bytes)" -ForegroundColor Green
}

if ($IncludeBody) {
    $bodyUrl = "$base/docs/journal/{0:D3}-wechat-body.txt" -f $Episode
    $bodyOut = Join-Path $root "docs" "journal" ("{0:D3}-wechat-body.txt" -f $Episode)
    New-Item -ItemType Directory -Force -Path (Split-Path $bodyOut) | Out-Null
    Write-Host "GET $bodyUrl"
    & curl.exe -fSL --retry 3 -o $bodyOut $bodyUrl
    Write-Host "  -> $bodyOut" -ForegroundColor Green
}

Write-Host "`nDone. Upload from: $dest" -ForegroundColor Cyan