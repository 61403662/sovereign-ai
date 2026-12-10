@echo off
REM P1 fine-tune prerequisite baseline on Deploy (see deploy-verify-p1-baseline.ps1)
cd /d "%~dp0.."
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0deploy-verify-p1-baseline.ps1" %*