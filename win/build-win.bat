@echo off
rem XR18-MIDI-MIXER(WIN) - Windows exe 만들기 (Python 3.11 + PyInstaller)
chcp 65001 >nul
cd /d "%~dp0"
for /f "tokens=3" %%a in ('findstr /b /c:"APP_VERSION =" "XR18-MIDI-MIXER(WIN).pyw"') do set VER=%%~a
python -m pip install --quiet -r requirements-win.txt
copy /y "..\assets\SMC-X18.ico" . >nul
copy /y "..\assets\SMC-X18.png" . >nul
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "XR18-MIDI-MIXER(WIN) v%VER%" ^
  --icon "SMC-X18.ico" --add-data "SMC-X18.ico;." --add-data "SMC-X18.png;." ^
  --hidden-import mido.backends.rtmidi --hidden-import rtmidi --collect-submodules pythonosc ^
  --collect-all bleak --collect-all winrt "XR18-MIDI-MIXER(WIN).pyw"
echo.
echo 완료: dist\XR18-MIDI-MIXER(WIN) v%VER%.exe
pause
