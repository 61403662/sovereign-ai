@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0p1-weight-rule-probe.ps1" %*