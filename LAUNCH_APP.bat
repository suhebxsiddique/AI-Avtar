@echo off
cls
echo.
echo ============================================================
echo          AI AVATAR - STARTING APPLICATION
echo ============================================================
echo.
echo Companions: Suheb, Rohit, Arif
echo Powered by: Google Gemini AI
echo.
echo ============================================================
echo.

REM Start Backend
echo [1/2] Starting Backend Server (Port 8001)...
cd /d "%~dp0backend"
start "AI Avatar Backend - DO NOT CLOSE" cmd /k "call venv\Scripts\activate.bat && python start_simple.py"

REM Wait for backend
echo Waiting for backend to start...
timeout /t 6 /nobreak >nul

REM Start Frontend
cd /d "%~dp0frontend"
echo.
echo [2/2] Starting Frontend Server (Port 3000)...
start "AI Avatar Frontend - DO NOT CLOSE" cmd /k "npm run dev"

REM Wait for frontend
echo Waiting for frontend to start...
timeout /t 8 /nobreak >nul

REM Open browser
echo.
echo [3/3] Opening Browser...
start http://localhost:3000

echo.
echo ============================================================
echo              APPLICATION IS STARTING!
echo ============================================================
echo.
echo Two command windows should have opened:
echo   [1] Backend Server  - Port 8001
echo   [2] Frontend Server - Port 3000
echo.
echo Your browser will open shortly at:
echo   http://localhost:3000
echo.
echo DO NOT CLOSE THE TWO SERVER WINDOWS!
echo.
echo ============================================================
echo.
echo Press any key to close this window...
echo (The servers will continue running)
echo.
pause >nul
