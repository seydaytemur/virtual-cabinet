@echo off
cd /d "%~dp0backend"

if not exist venv (
    echo Once setup.bat calistirmaniz gerekiyor.
    pause
    exit /b 1
)

echo Virtual Cabinet baslatiliyor...
echo Admin panel: http://localhost:8420
echo Durdurmak icin bu pencereyi kapatin veya Ctrl+C.
echo.

venv\Scripts\python.exe main.py
pause
