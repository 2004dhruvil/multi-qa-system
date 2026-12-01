@echo off
echo ================================================
echo   Multi-Document QA System - Frontend Startup
echo ================================================
echo.

cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo [1/2] Installing npm packages (this may take a minute)...
    npm install
    echo Done.
) else (
    echo [1/2] node_modules already installed.
)

echo [2/2] Starting Vite dev server on http://localhost:5173
echo.
echo  Open your browser at: http://localhost:5173
echo  Press Ctrl+C to stop.
echo.
npm run dev

pause
