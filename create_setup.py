#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys
import shutil
import zipfile
from pathlib import Path

# Fix console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("Creating Setup Package - ETUSAT APPROVISIONNEMENT")
print("=" * 60)

# Create setup folder
setup_folder = "ETUSAT_APPROVISIONNEMENT_Setup"
if os.path.exists(setup_folder):
    shutil.rmtree(setup_folder)
os.makedirs(setup_folder)

print(f"\n✓ Created setup folder")

# Copy executable
exe_src = "dist/etusat_approvisionnement.exe"
exe_dest = os.path.join(setup_folder, "etusat_approvisionnement.exe")
if os.path.exists(exe_src):
    shutil.copy2(exe_src, exe_dest)
    print(f"✓ Copied executable")
else:
    print(f"X Executable not found")
    exit(1)

# Copy src folder
src_folder = "src"
dest_src = os.path.join(setup_folder, "src")
if os.path.exists(src_folder):
    shutil.copytree(src_folder, dest_src)
    print(f"✓ Copied src folder")

# Copy database
db_src = "app_data.db"
if os.path.exists(db_src):
    shutil.copy2(db_src, os.path.join(setup_folder, "app_data.db"))
    print(f"✓ Copied database")

# Copy documentation
for file in ["README.md", "LICENSE.txt"]:
    if os.path.exists(file):
        shutil.copy2(file, os.path.join(setup_folder, file))
        print(f"✓ Copied {file}")

# Create installation script
install_script = """@echo off
echo ========================================
echo ETUSAT APPROVISIONNEMENT - Installation
echo ========================================
echo.

set INSTALL_DIR=C:\\Program Files\\ETUSAT APPROVISIONNEMENT

echo Creating installation directory...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo Copying files...
xcopy /E /I /Y * "%INSTALL_DIR%"

echo Creating desktop shortcut...
powershell "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('%USERPROFILE%\\Desktop\\ETUSAT APPROVISIONNEMENT.lnk'); $s.TargetPath = '%INSTALL_DIR%\\etusat_approvisionnement.exe'; $s.Save()"

echo Creating start menu shortcut...
if not exist "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\ETUSAT APPROVISIONNEMENT" mkdir "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\ETUSAT APPROVISIONNEMENT"
powershell "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\ETUSAT APPROVISIONNEMENT\\ETUSAT APPROVISIONNEMENT.lnk'); $s.TargetPath = '%INSTALL_DIR%\\etusat_approvisionnement.exe'; $s.Save()"

echo.
echo ========================================
echo Installation completed successfully!
echo ========================================
echo.
echo The application has been installed to: %INSTALL_DIR%
echo Shortcuts created on Desktop and Start Menu
echo.
pause
"""

install_bat = os.path.join(setup_folder, "INSTALL.bat")
with open(install_bat, 'w', encoding='utf-8') as f:
    f.write(install_script)
print(f"✓ Created installation script")

# Create README for setup
readme_content = """# ETUSAT APPROVISIONNEMENT - Setup Package

## Installation:

### Method 1 (Recommended):
1. Right-click on INSTALL.bat
2. Select "Run as Administrator"
3. Follow the instructions

### Method 2 (Manual):
1. Copy all files to C:\\Program Files\\ETUSAT APPROVISIONNEMENT
2. Run etusat_approvisionnement.exe

## System Requirements:
- Windows 10/11
- 4GB RAM minimum
- 500MB free disk space

## Support:
For help and support, please contact your system administrator.

"""

setup_readme = os.path.join(setup_folder, "README.txt")
with open(setup_readme, 'w', encoding='utf-8') as f:
    f.write(readme_content)
print(f"✓ Created setup README")

# Create ZIP file
zip_name = "ETUSAT_APPROVISIONNEMENT_Setup_v2.1.0.zip"
print(f"\n✓ Creating ZIP archive...")

with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(setup_folder):
        for file in files:
            file_path = os.path.join(root, file)
            arcname = os.path.relpath(file_path, setup_folder)
            zipf.write(file_path, arcname)

print(f"✓ Created ZIP: {zip_name}")

print("\n" + "=" * 60)
print("Setup package created successfully!")
print("=" * 60)
print(f"\nReady files:")
print(f"1. Folder: {setup_folder}")
print(f"2. ZIP file: {zip_name}")
print("\nYou can copy the folder or ZIP file to any computer and run INSTALL.bat")
print("=" * 60)
