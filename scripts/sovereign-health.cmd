@echo off
cd /d "%~dp0.."
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sovereign-health.ps1" %*
exit /b %ERRORLEVEL%