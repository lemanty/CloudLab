@echo off
cd /d "%~dp0"
set "PY=..\..\..\work\cloud\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
"%PY%" app.py
if errorlevel 1 pause
