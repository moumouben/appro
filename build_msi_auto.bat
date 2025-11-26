@echo off
REM ========================================
REM  Build MSI Installer - AUTOMATED VERSION
REM  Uses WiX Heat to automatically harvest all files
REM ========================================

setlocal enabledelayedexpansion

echo ========================================
echo   ETUSAT APPROVISIONNEMENT
echo   Automated MSI Builder
echo ========================================
echo.

REM Step 1: Verify WiX installation
echo [1/7] Verifying WiX Toolset...
where candle.exe >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] WiX Toolset not found in PATH!
    echo.
    echo Please install WiX Toolset v3.11+ from:
    echo https://wixtoolset.org/releases/
    echo.
    echo Then add to PATH: C:\Program Files (x86)\WiX Toolset v3.11\bin
    pause
    exit /b 1
)
echo [OK] WiX Toolset found

REM Step 2: Verify PyInstaller
echo.
echo [2/7] Verifying PyInstaller...
pip show pyinstaller >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] PyInstaller not found, installing...
    pip install pyinstaller
)
echo [OK] PyInstaller ready

REM Step 3: Build application
echo.
echo [3/7] Building application...
echo This will take a few minutes, please wait...
echo.

if exist "dist\main" (
    echo [INFO] Cleaning old build...
    rmdir /s /q "dist\main"
)

if exist "build" (
    rmdir /s /q "build"
)

pyinstaller --name "main" ^
            --onedir ^
            --windowed ^
            --icon=icon.ico ^
            --add-data "src;src" ^
            --add-data "app.db;." ^
            --clean ^
            main.py

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] PyInstaller failed!
    pause
    exit /b 1
)
echo [OK] Application built to dist\main\

REM Step 4: Create license file
echo.
echo [4/7] Creating license...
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
echo [OK] License ready

REM Step 5: Use Heat to harvest files
echo.
echo [5/7] Harvesting files with Heat...
heat.exe dir "dist\main" ^
    -cg AppFiles ^
    -gg ^
    -scom ^
    -sreg ^
    -srd ^
    -sfrag ^
    -dr INSTALLFOLDER ^
    -var var.SourceDir ^
    -out harvested_files.wxs

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Heat harvesting failed!
    pause
    exit /b 1
)
echo [OK] Files harvested

REM Step 6: Compile WiX sources
echo.
echo [6/7] Compiling WiX sources...
candle.exe installer_auto.wxs harvested_files.wxs -dSourceDir="dist\main" -out obj\

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Candle compilation failed!
    pause
    exit /b 1
)
echo [OK] Compilation successful

REM Step 7: Link and create MSI
echo.
echo [7/7] Creating MSI package...
light.exe obj\installer_auto.wixobj obj\harvested_files.wixobj ^
    -ext WixUIExtension ^
    -ext WixUtilExtension ^
    -out "ETUSAT_APPROVISIONNEMENT_Setup.msi" ^
    -sval

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Light linking failed!
    pause
    exit /b 1
)

REM Cleanup
echo.
echo Cleaning up...
if exist "obj" rmdir /s /q "obj"
if exist "harvested_files.wxs" del "harvested_files.wxs"
if exist "*.wixpdb" del "*.wixpdb"

echo.
echo ========================================
echo           BUILD COMPLETE!
echo ========================================
echo.
echo MSI Installer created:
echo   ETUSAT_APPROVISIONNEMENT_Setup.msi
echo.
echo File size:
dir /b ETUSAT_APPROVISIONNEMENT_Setup.msi | findstr .
for %%A in (ETUSAT_APPROVISIONNEMENT_Setup.msi) do echo   %%~zA bytes
echo.
echo Ready for distribution on Windows 7/8/10/11
echo.
pause
