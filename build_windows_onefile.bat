@echo off
setlocal
cd /d %~dp0

if not exist .venv (
    py -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt

rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul

pyinstaller --noconfirm --clean --windowed --onefile --icon assets\birthday.ico --name BirthdayReminder --add-data "assets;assets" main.py

echo.
echo Build complete.
echo EXE file: %cd%\dist\BirthdayReminder.exe
pause
