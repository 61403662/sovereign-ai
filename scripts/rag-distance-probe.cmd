@echo off
setlocal
cd /d %~dp0..
if "%~1"=="" (
  echo Usage: rag-distance-probe.cmd "your question"
  exit /b 1
)
.\.venv\Scripts\python.exe -m sovereign_ai.ask.rag_probe %*
exit /b %ERRORLEVEL%