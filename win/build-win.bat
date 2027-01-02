@echo off
rem GoMix(WIN) - Windows exe 만들기 (Python 3.11 + PyInstaller)
chcp 65001 >nul
cd /d "%~dp0"
for /f "tokens=3" %%a in ('findstr /b /c:"APP_VERSION =" "GoMix(WIN).pyw"') do set VER=%%~a
python -m pip install --quiet -r requirements-win.txt
copy /y "..\assets\GoMix.ico" . >nul
copy /y "..\assets\GoMix.png" . >nul
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "GoMix(WIN) v%VER%" ^
  --paths "..\core" --icon "GoMix.ico" --add-data "GoMix.ico;." --add-data "GoMix.png;." ^
  --hidden-import mido.backends.rtmidi --hidden-import rtmidi --collect-submodules pythonosc ^
  --collect-all bleak --collect-all winrt "GoMix(WIN).pyw"
echo.
echo 완료: dist\GoMix(WIN) v%VER%.exe
pause
