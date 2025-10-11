@echo off
cls
echo.
echo ========================================
echo   AI Avatar - Easy Startup
echo ========================================
echo.
echo This will start BOTH servers automatically!
echo.
echo Companions: Suheb, Rohit, Arif
echo Features: Chat, Voice, Video Calls
echo.
echo ========================================
echo.
pause

echo.
echo [1/2] Starting Backend Server...
cd /d "%~dp0backend"
start "Backend - DO NOT CLOSE" cmd /k "call venv\Scripts\activate.bat && python run_server.py"

echo.
echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

echo.
echo [2/2] Starting Frontend...
cd /d "%~dp0frontend"

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
    echo.
)

start "Frontend - DO NOT CLOSE" cmd /k "npm run dev"

echo.
echo Waiting for frontend to start...
timeout /t 8 /nobreak >nul

echo.
echo [3/3] Opening Browser...
start http://localhost:3000

echo.
echo ========================================
echo   ✓ Application Started!
echo ========================================
echo.
echo Two windows have opened:
echo   1. Backend Server (port 8001)
echo   2. Frontend Server (port 3000)
echo.
echo DO NOT CLOSE those windows!
echo.
echo Your browser should open automatically.
echo If not, go to: http://localhost:3000
echo.
echo ========================================
echo.
echo Press any key to close this window...
echo (The servers will keep running)
pause >nul
