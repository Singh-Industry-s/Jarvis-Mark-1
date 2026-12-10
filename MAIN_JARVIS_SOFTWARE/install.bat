@echo off
setlocal
cd /d "%~dp0.."

echo ============================================================
echo   JARVIS MARK I - Windows Setup
echo ============================================================

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    where uv >nul 2>&1
    if %errorlevel%==0 (
        uv python install 3.11
        for /f "delims=" %%P in ('uv python find 3.11') do set "PY_EXE=%%P"
    )
    if defined PY_EXE (
        "%PY_EXE%" -m venv .venv
    ) else (
        python -m venv .venv
    )
)

echo Installing dependencies...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt

if not exist ".env" if exist ".env.example" (
    copy ".env.example" ".env" >nul
    echo Created .env from .env.example - please add your API keys if needed.
)

echo.
echo Setup complete! Run run_jarvis.bat from the project root to launch JARVIS.
pause
