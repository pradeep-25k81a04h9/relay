@echo off
setlocal
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto deps
py -3 -m venv .venv
if errorlevel 1 python -m venv .venv
if errorlevel 1 goto failed
:deps
.venv\Scripts\python.exe -c "import fastapi,httpx,uvicorn" 2>nul
if not errorlevel 1 goto ready
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed
:ready
.venv\Scripts\python.exe launch.py
if errorlevel 1 goto failed
exit /b
:failed
echo Install Python 3.11+ with tkinter and pip, and check internet access.
echo Opening the offline demo instead.
start "" "%~dp0Relay.html"
pause
