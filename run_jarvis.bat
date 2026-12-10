@echo off
setlocal
cd /d "%~dp0"
set QT_QPA_PLATFORM=

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Running installer...
    call "MAIN_JARVIS_SOFTWARE\install.bat"
)

echo Launching JARVIS Ultimate GUI...
".venv\Scripts\python.exe" "MAIN_JARVIS_SOFTWARE\jarvisgui.py"
if %errorlevel% neq 0 (
    echo.
    echo JARVIS exited with error code %errorlevel%.
    pause
)
