@echo off
REM Create a one-file legacy EXE for Windows 7/8 using PyInstaller (requires PyQt5 venv)
REM 1. Activate legacy venv: call .venv_legacy\Scripts\activate.bat
REM 2. Install pyinstaller: pip install pyinstaller
REM 3. Run the build:
REM    pyinstaller --noconfirm --onefile --name etusat_appro_legacy.exe main.py
REM NOTE: After bundling, you may need to copy the Qt 'platforms' folder into the exe folder (if using onefile, use additional hooks)

if "%1"=="" (
    echo Usage: build_pyinstaller_legacy.bat [venv_path]
    echo Example: build_pyinstaller_legacy.bat .venv_legacy
    goto :eof
)

set VENV=%~1
call %VENV%\Scripts\activate.bat
pip install -U pyinstaller
REM Locate PyQt5 plugin folder for inclusion
set PYQT5_PLUGIN_DIR=
for /f "delims=" %%i in ('python -c "import PyQt5; import os; import PyQt5.QtCore as QtCore; print(os.path.join(os.path.dirname(PyQt5.__file__), 'Qt', 'plugins'))"') do set PYQT5_PLUGIN_DIR=%%i

if defined PYQT5_PLUGIN_DIR (
    echo Found PyQt5 plugins dir: %PYQT5_PLUGIN_DIR%
    pyinstaller --noconfirm --onefile --name etusat_appro_legacy.exe --add-data "%PYQT5_PLUGIN_DIR%\platforms;platforms" main.py
) else (
    echo PyQt5 plugins dir not found; building without plugin include
    pyinstaller --noconfirm --onefile --name etusat_appro_legacy.exe main.py
)

if %ERRORLEVEL% neq 0 (
    echo Build failed
    pause
    exit /b %ERRORLEVEL%
) else (
    echo Build completed. Check dist\etusat_appro_legacy.exe
)

pause
