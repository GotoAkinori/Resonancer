@echo off
chcp 65001 > nul
setlocal

cd /d "%~dp0"

if not exist backend\venv (
    echo [ERROR] Python virtual environment not found. Please run 'install.bat' first.
    pause
    exit /b 1
)

cd backend

echo ========================================================
echo   Resonancer API server is starting...
echo   Press Ctrl+C to stop the server.
echo ========================================================
echo.

call venv\Scripts\activate

REM start the server on host 0.0.0.0 with reload enabled
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000