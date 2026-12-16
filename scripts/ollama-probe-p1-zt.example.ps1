# One-shot Ollama chat probe (UTF-8 safe for Chinese on Windows PowerShell).
# Usage:
#   cd E:\sovereign-ai-repo
#   .\scripts\ollama-probe-p1-zt.example.ps1
#   .\scripts\ollama-probe-p1-zt.example.ps1 -Model qwen2.5:7b-instruct-q4_K_M

param(
    [string]$Model = "qwen2.5:7b-instruct-q4_K_M-p1-zt",
    [string]$Question = "P1 探针里批号前缀是什么？"
)

$ErrorActionPreference = "Stop"
$uri = "http://127.0.0.1:11434/api/chat"
$payload = [ordered]@{
    model    = $Model
    messages = @(
        @{ role = "user"; content = $Question }
    )
    stream  = $false
    options = @{
        temperature = 0
        num_predict = 64
    }
}
$json = $payload | ConvertTo-Json -Depth 6 -Compress
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Write-Host "Model: $Model"
Write-Host "Q: $Question"
Write-Host "---"
$r = Invoke-RestMethod -Uri $uri -Method Post -Body $bytes -ContentType "application/json; charset=utf-8"
Write-Host $r.message.content
if ($r.message.content -match "ZT-") {
    Write-Host "---"
    Write-Host "PASS (contains ZT-)"
    exit 0
}
Write-Host "---"
Write-Host "FAIL (no ZT- in reply)"
exit 1