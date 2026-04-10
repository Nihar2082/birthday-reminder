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

pyinstaller --clean BirthdayReminder.spec

echo.
echo Build complete.
echo EXE folder: %cd%\dist\BirthdayReminder
pause
