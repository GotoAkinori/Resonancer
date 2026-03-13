@echo off
chcp 65001 > nul
setlocal

echo ========================================================
echo   Resonancer 環境構築バッチ
echo ========================================================

cd /d "%~dp0"

REM check if backend directory exists
if not exist backend (
    echo [ERROR] 'backend' directory is not found.
    echo Please ensure the directory structure matches the proposed layout with <backend folder>.
    pause
    exit /b 1
)

cd backend

echo.
echo [1/3] Python virtual environment (venv) creation...
if not exist venv (
    python -m venv venv
) else (
    echo Already exists, skipping.
)

echo.
echo [2/3] Activating virtual environment...
call venv\Scripts\activate

echo.
echo [3/3] Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo [SUCCESS] Installation completed successfully.
echo You can now run 'run.bat' to start the server.
pause
