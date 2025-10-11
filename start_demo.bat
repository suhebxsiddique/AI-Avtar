@echo off
echo Starting AI Companion Video Call Demo...
echo.

echo Starting Redis server...
start "Redis" cmd /k "redis-server"

echo Waiting for Redis to start...
timeout /t 3 /nobreak > nul

echo Starting Backend Server...
start "Backend" cmd /k "cd backend && python start.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo Starting Frontend Server...
start "Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo Demo is starting up...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to close this window...
pause > nul


