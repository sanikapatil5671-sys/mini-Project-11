@echo off
color 0A
title Object Color Tracker - Easy Start
pushd "%~dp0"
echo =============================================
echo   Object Color Tracker - VS Code Easy Runner
echo =============================================
echo.
if not exist app.py (
    echo ERROR: app.py not found in this folder.
    echo You are in: %CD%
    echo Extract the ZIP first, then run START_APP.bat from extracted folder.
    pause
    exit /b 1
)
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)
call .venv\Scripts\activate.bat
echo Installing required packages...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo.
echo Starting app...
echo Browser: http://127.0.0.1:5000
echo.
python app.py --open
pause
