@echo off
REM RAG Knowledge Base - Startup Script (Windows)

echo 🚀 RAG Knowledge Base - Starting Both Servers
echo =============================================

REM Check if backend dependencies are installed
if not exist "backend\venv" (
    echo Creating Python virtual environment...
    cd backend
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    cd ..
)

REM Check if frontend dependencies are installed
if not exist "frontend\node_modules" (
    echo Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

REM Start backend
echo Starting Backend (FastAPI) on port 8000...
cd backend
call venv\Scripts\activate.bat
start cmd /k "python -m uvicorn app.main:app --reload --port 8000"
cd ..

timeout /t 2

REM Start frontend
echo Starting Frontend (Vue.js) on port 5173...
cd frontend
start cmd /k "npm run dev"
cd ..

echo.
echo ✅ Both servers started!
echo.
echo 📍 Frontend: http://localhost:5173
echo 📍 Backend:  http://localhost:8000
echo 📍 API Docs: http://localhost:8000/docs
echo.
