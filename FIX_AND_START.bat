@echo off
echo ================================================
echo   AI Avatar - Quick Production Fix
echo ================================================
echo.

echo Step 1: Stopping any running servers...
taskkill /F /IM node.exe 2>nul
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Step 2: Installing production dependencies...
cd backend
pip install slowapi redis httpx >nul 2>&1
cd ..

echo.
echo Step 3: Starting Backend Server (Port 8001)...
cd backend
start "AI Avatar Backend" cmd /k "python run_server.py"
cd ..

echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

echo.
echo Step 4: Starting Frontend Server (Port 3000)...
cd frontend
start "AI Avatar Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ================================================
echo   Servers Starting...
echo ================================================
echo.
echo Backend:  http://localhost:8001
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8001/docs
echo.
echo Wait 10 seconds then open: http://localhost:3000
echo.
echo Press any key to open in browser...
pause >nul

timeout /t 10 /nobreak >nul
start http://localhost:3000

echo.
echo ================================================
echo   Both servers are running!
echo ================================================
echo.
echo To stop servers: Close the terminal windows
echo or press Ctrl+C in each window
echo.
pause
