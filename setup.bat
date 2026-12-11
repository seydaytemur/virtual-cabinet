@echo off
setlocal

cd /d "%~dp0backend"

if not exist venv (
    echo [1/3] Sanal ortam olusturuluyor...
    python -m venv venv
)

echo [2/3] Bagimliliklar kuruluyor...
call venv\Scripts\pip.exe install -r requirements.txt

if not exist .env (
    echo [3/3] .env dosyasi olusturuluyor...
    copy .env.example .env >nul
) else (
    echo [3/3] .env zaten mevcut, atlaniyor.
)

echo.
echo Kurulum tamamlandi. Baslatmak icin start.bat calistirin.
pause
