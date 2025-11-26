@echo off
REM Build and setup script for legacy Windows (Windows 7/8) using PyQt5
SETLOCAL ENABLEDELAYEDEXPANSION

:: 1. Ensure Python 3.8 or 3.9 is installed and on PATH.
:: 2. Run this script from project root.

python -V
if %ERRORLEVEL% neq 0 (
    echo Python not found. Please install Python 3.8 or 3.9.
    pause
    exit /b 1
)

python -m venv .venv_legacy
call .venv_legacy\Scripts\activate.bat
python -m pip install -U pip setuptools wheel
pip install -r requirements_legacy.txt

echo Installing completed. You can run the application with:
echo .venv_legacy\Scripts\activate.bat ^& python main.py

pause
