@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Running installer...
    call "MAIN_JARVIS_SOFTWARE\install.bat"
)

echo Launching JARVIS CLI Mode...
".venv\Scripts\python.exe" "MAIN_JARVIS_SOFTWARE\jarvis.py"
pause
