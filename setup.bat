@echo off
REM RAG Knowledge Base - Auto Setup Script (Windows)

setlocal enabledelayedexpansion

cls
echo 🚀 RAG Knowledge Base - Auto Setup (Windows)
echo =============================================
echo.

REM Check Python
echo 📋 Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 3 not found
    echo    Install from: https://www.python.org/
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION%

REM Check Node.js
echo 📋 Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found
    echo    Install from: https://nodejs.org/
    exit /b 1
)
for /f %%i in ('node --version') do set NODE_VERSION=%%i
echo ✅ Node.js %NODE_VERSION%

REM Backend Setup
echo.
echo 📦 Setting up Backend...
cd backend

REM Create venv
if not exist "venv" (
    echo    Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install dependencies
echo    Installing dependencies...
pip install -q -r requirements.txt

REM Copy .env if not exists
if not exist ".env" (
    echo    Creating .env file...
    copy .env.example .env
    echo    ⚠️  Edit backend\.env with your OpenAI key (optional)
)

cd ..
echo ✅ Backend setup complete

REM Frontend Setup
echo.
echo 📦 Setting up Frontend...
cd frontend

REM Install dependencies
if not exist "node_modules" (
    echo    Installing dependencies...
    call npm install --quiet
) else (
    echo    Dependencies already installed
)

cd ..
echo ✅ Frontend setup complete

REM Final checks
echo.
echo 🔍 Running health checks...
python health_check.py

echo.
echo 🎉 Setup complete!
echo.
echo 📍 To start the application:
echo    start.bat
echo.
echo Or manually open two command prompts:
echo    Terminal 1: cd backend ^& venv\Scripts\activate ^& uvicorn app.main:app --reload
echo    Terminal 2: cd frontend ^& npm run dev
echo.
pause
