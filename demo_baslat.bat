@echo off
rem PhishGuard demosunu baslatir ve tarayicida acar. Bu pencereyi demo bitene kadar kapatmayin.
title PhishGuard demo
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
chcp 65001 >nul
if exist ".venv\Scripts\python.exe" (".venv\Scripts\python.exe" -m demo.uygulama) else (python -m demo.uygulama)
pause
