@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements.txt || exit /b 1
.venv\Scripts\python.exe -X utf8 -m uvicorn src.main:app --host 0.0.0.0 --port 8000
