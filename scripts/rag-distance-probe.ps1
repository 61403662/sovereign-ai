Set-Location $PSScriptRoot\..
if (-not $args.Count) {
  Write-Host 'Usage: .\scripts\rag-distance-probe.ps1 "your question"'
  exit 1
}
& .\.venv\Scripts\python.exe -m sovereign_ai.ask.rag_probe @args
exit $LASTEXITCODE