@echo off
setlocal
cd /d %~dp0..
.\.venv\Scripts\python.exe -m sovereign_ai.ingest --status %*
exit /b %ERRORLEVEL%