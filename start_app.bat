@echo off
echo ========================================
echo AI Avatar Video Chat - Starting Application
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo [1/6] Setting up Backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/upgrade dependencies
echo Installing backend dependencies...
pip install -r requirements.txt --quiet

REM Check if .env file exists
if not exist ".env" (
    echo WARNING: .env file not found in backend folder
    echo Creating .env from example...
    copy env.example .env >nul 2>&1
)

echo.
echo [2/6] Starting Backend Server...
start "AI Avatar Backend" cmd /k "cd /d %cd% && venv\Scripts\activate.bat && python main.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

cd ..

echo.
echo [3/6] Setting up Frontend...
cd frontend

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
) else (
    echo Frontend dependencies already installed
)

REM Check if .env.local exists
if not exist ".env.local" (
    echo Creating .env.local...
    echo NEXT_PUBLIC_API_URL=http://localhost:8000 > .env.local
)

echo.
echo [4/6] Starting Frontend Development Server...
start "AI Avatar Frontend" cmd /k "cd /d %cd% && npm run dev"

cd ..

echo.
echo [5/6] Opening Application in Browser...
timeout /t 5 /nobreak >nul
start http://localhost:3000

echo.
echo ========================================
echo Application Started Successfully!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo AI Companions Available:
echo - Suheb: Friendly and enthusiastic tech companion
echo - Rohit: Professional AI assistant
echo - Arif: Tech-savvy innovator
echo.
echo Features:
echo [✓] Gemini AI Integration
echo [✓] Live Chat Mode
echo [✓] Voice Responses
echo [✓] Video Call Support
echo.
echo Press any key to view logs or Ctrl+C to exit...
pause >nul
