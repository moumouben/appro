@echo off
REM ========================================
REM  Build MSI Installer for ETUSAT APPROVISIONNEMENT
REM ========================================

echo ========================================
echo Building MSI Installer for ETUSAT
echo ========================================

REM Step 1: Check if WiX Toolset is installed
echo.
echo [1/6] Checking for WiX Toolset...
where candle.exe >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: WiX Toolset not found!
    echo.
    echo Please install WiX Toolset v3.11 or higher from:
    echo https://wixtoolset.org/releases/
    echo.
    echo Then add WiX bin directory to PATH, typically:
    echo C:\Program Files (x86)\WiX Toolset v3.11\bin
    echo.
    pause
    exit /b 1
)
echo [OK] WiX Toolset found!

REM Step 2: Check if PyInstaller is installed
echo.
echo [2/6] Checking for PyInstaller...
pip show pyinstaller >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to install PyInstaller!
        pause
        exit /b 1
    )
)
echo [OK] PyInstaller found!

REM Step 3: Build the Python application
echo.
echo [3/6] Building application with PyInstaller...
echo This may take several minutes...
echo.

pyinstaller --name "main" --onedir --windowed --icon=icon.ico --add-data "src;src" --add-data "app.db;." --clean main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: PyInstaller build failed!
    echo Please check the error messages above.
    pause
    exit /b 1
)
echo [OK] Application built successfully!

REM Step 4: Create license file if it doesn't exist
echo.
echo [4/6] Creating license file...
if not exist "License.rtf" (
    (
        echo {\rtf1\ansi\deff0 {\fonttbl {\f0 Times New Roman;}}
        echo {\colortbl;\red0\green0\blue0;}
        echo \f0\fs24
        echo ETUSAT APPROVISIONNEMENT - End User License Agreement\par
        echo \par
        echo Copyright (c^) 2025 ETUSAT. All rights reserved.\par
        echo \par
        echo This software is provided as-is without warranty.\par
        echo }
    ) > License.rtf
)
echo [OK] License file ready!

REM Step 5: Compile WiX source to object file
echo.
echo [5/6] Compiling WiX source...
candle.exe installer.wxs -out installer.wixobj

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: WiX compilation failed!
    echo Please check installer.wxs for errors.
    pause
    exit /b 1
)
echo [OK] WiX source compiled!

REM Step 6: Link object file to create MSI
echo.
echo [6/6] Creating MSI installer...
light.exe installer.wixobj -out "ETUSAT_APPROVISIONNEMENT_Setup.msi" -ext WixUIExtension -sval

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Failed to create MSI!
    echo Please check the error messages above.
    pause
    exit /b 1
)

REM Cleanup
echo.
echo Cleaning up temporary files...
if exist installer.wixobj del installer.wixobj
if exist ETUSAT_APPROVISIONNEMENT_Setup.wixpdb del ETUSAT_APPROVISIONNEMENT_Setup.wixpdb

echo.
echo ========================================
echo        SUCCESS!
echo ========================================
echo.
echo MSI installer created successfully:
echo   ETUSAT_APPROVISIONNEMENT_Setup.msi
echo.
echo You can now distribute this .msi file to install
echo the application on Windows 7, 8, 10, and 11.
echo.
echo To install:
echo   - Double-click the .msi file
echo   - Or use: msiexec /i ETUSAT_APPROVISIONNEMENT_Setup.msi
echo.
pause
