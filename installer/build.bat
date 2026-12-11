@echo off
setlocal
cd /d "%~dp0"

if not exist .venv (
    python -m venv .venv || goto :error
)

echo [1/3] Bagimliliklar kuruluyor...
.venv\Scripts\python.exe -m pip install -q --disable-pip-version-check -r requirements-build.txt || goto :error

echo [2/3] Uygulama paketleniyor...
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --log-level WARN --distpath dist --workpath build VirtualCabinet.spec || goto :error

echo [3/3] Kurulum dosyasi olusturuluyor...
set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
    echo Inno Setup 6 bulunamadi: winget install JRSoftware.InnoSetup
    goto :error
)
"%ISCC%" /Q setup.iss || goto :error

echo.
echo Hazir: %~dp0Output\VirtualCabinetSetup.exe
exit /b 0

:error
echo.
echo HATA: derleme tamamlanamadi.
exit /b 1
