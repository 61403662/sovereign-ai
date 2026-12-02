@echo off
setlocal
cd /d %~dp0..
.\.venv\Scripts\python.exe scripts\prepare-wechat-images.py %*
exit /b %ERRORLEVEL%