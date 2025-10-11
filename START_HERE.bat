@echo off
cls
echo ========================================
echo AI Avatar - Quick Start
echo ========================================
echo.

REM Start Backend
echo [1/3] Starting Backend Server...
cd /d "%~dp0backend"
start "AI Avatar Backend" cmd /c "call venv\Scripts\activate.bat && python start_server.py"

echo Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

REM Start Frontend
cd /d "%~dp0frontend"
echo.
echo [2/3] Starting Frontend...

REM Check if node_modules exists, if not install
if not exist "node_modules" (
    echo Installing frontend dependencies (this may take a moment)...
    call npm install
)

start "AI Avatar Frontend" cmd /c "npm run dev"

timeout /t 3 /nobreak >nul

echo.
echo [3/3] Opening Browser...
timeout /t 5 /nobreak >nul
start http://localhost:3000

echo.
echo ========================================
echo ✓ Application Started!
echo ========================================
echo.
echo Backend: http://localhost:8001
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8001/docs
echo.
echo AI Companions: Suheb, Rohit, Arif
echo Features: Live Chat, Voice, Video Calls
echo.
echo Press any key to exit this launcher...
echo (Servers will continue running in separate windows)
pause >nul
