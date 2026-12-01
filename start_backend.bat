@echo off
echo ================================================
echo   Multi-Document QA System - Backend Startup
echo ================================================
echo.

cd /d "%~dp0backend"

if not exist "venv" (
    echo [1/4] Creating virtual environment...
    py -3.11 -m venv venv 2>nul || python -m venv venv
    echo Done.
) else (
    echo [1/4] Virtual environment already exists.
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing dependencies...
pip install -r requirements.txt --quiet

echo [4/4] Starting FastAPI server on http://localhost:8000
echo.
echo  API Docs: http://localhost:8000/docs
echo  Press Ctrl+C to stop.
echo.
python run.py

pause
