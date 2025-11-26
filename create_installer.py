#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import shutil
import sys
import subprocess
import winreg
from pathlib import Path

INSTALL_DIR = r"C:\Program Files\etusat approvisionnement"
APP_EXE = os.path.join(INSTALL_DIR, "etusat_approvisionnement.exe")
SOURCE_DIR = r"c:\Users\INFORMATICIEN_ETUS\Desktop\appro"

def create_directory_structure():
    """Create installation directory"""
    print(f"Creating installation directory: {INSTALL_DIR}")
    os.makedirs(INSTALL_DIR, exist_ok=True)
    print("✓ Directory created")

def copy_files():
    """Copy application files"""
    print("\nCopying application files...")
    
    # Copy main EXE
    src_exe = os.path.join(SOURCE_DIR, "dist", "etusat_approvisionnement.exe")
    if os.path.exists(src_exe):
        shutil.copy2(src_exe, APP_EXE)
        print(f"✓ Copied executable to {APP_EXE}")
    else:
        print(f"✗ EXE not found: {src_exe}")
        return False
    
    # Copy src folder
    src_folder = os.path.join(SOURCE_DIR, "src")
    dest_src = os.path.join(INSTALL_DIR, "src")
    if os.path.exists(src_folder):
        if os.path.exists(dest_src):
            shutil.rmtree(dest_src)
        shutil.copytree(src_folder, dest_src)
        print(f"✓ Copied src folder")
    
    # Copy database
    src_db = os.path.join(SOURCE_DIR, "app_data.db")
    if os.path.exists(src_db):
        shutil.copy2(src_db, os.path.join(INSTALL_DIR, "app_data.db"))
        print(f"✓ Copied database")
    
    # Copy config files
    for file in ["requirements.txt", "README.md", "LICENSE.txt"]:
        src = os.path.join(SOURCE_DIR, file)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(INSTALL_DIR, file))
            print(f"✓ Copied {file}")
    
    return True

def create_shortcuts():
    """Create shortcuts for Start Menu and Desktop"""
    print("\nCreating shortcuts...")
    
    try:
        import win32com.client
        
        shell = win32com.client.Dispatch("WScript.Shell")
        
        # Desktop shortcut
        desktop_dir = os.path.expandvars(r"%USERPROFILE%\Desktop")
        desktop_shortcut = os.path.join(desktop_dir, "etusat approvisionnement.lnk")
        
        shortcut = shell.CreateShortCut(desktop_shortcut)
        shortcut.TargetPath = APP_EXE
        shortcut.WorkingDirectory = INSTALL_DIR
        shortcut.IconLocation = APP_EXE
        shortcut.Description = "etusat approvisionnement - Supply Management System"
        shortcut.save()
        print(f"✓ Created desktop shortcut")
        
        # Start Menu shortcut
        start_menu_dir = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs")
        app_folder = os.path.join(start_menu_dir, "etusat approvisionnement")
        os.makedirs(app_folder, exist_ok=True)
        
        start_menu_shortcut = os.path.join(app_folder, "etusat approvisionnement.lnk")
        
        shortcut = shell.CreateShortCut(start_menu_shortcut)
        shortcut.TargetPath = APP_EXE
        shortcut.WorkingDirectory = INSTALL_DIR
        shortcut.IconLocation = APP_EXE
        shortcut.Description = "etusat approvisionnement - Supply Management System"
        shortcut.save()
        print(f"✓ Created Start Menu shortcut")
        
        return True
    
    except ImportError:
        print("⚠ win32com not available, installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pywin32", "-q"])
        print("⚠ Please run the installer again after pip finishes")
        return True
    except Exception as e:
        print(f"✗ Error creating shortcuts: {e}")
        return False

def register_uninstaller():
    """Register uninstaller in Windows Registry"""
    print("\nRegistering uninstaller...")
    
    try:
        reg_path = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\etusat approvisionnement"
        
        with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, reg_path) as key:
            winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "etusat approvisionnement v2.1.0")
            winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "2.0")
            winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, INSTALL_DIR)
            winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{APP_EXE}" --uninstall')
            winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, APP_EXE)
            winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "Supply Management System")
        
        print("✓ Registered uninstaller")
        return True
    except Exception as e:
        print(f"✗ Error registering uninstaller: {e}")
        return False

def main():
    """Main installation process"""
    print("=" * 60)
    print("etusat approvisionnement Installation")
    print("=" * 60)
    
    if not os.path.isfile(os.path.join(SOURCE_DIR, "dist", "etusat_approvisionnement.exe")):
        print("✗ EXE file not found. Please build it first with PyInstaller.")
        sys.exit(1)
    
    try:
        create_directory_structure()
        if not copy_files():
            print("✗ Installation failed: Could not copy files")
            sys.exit(1)
        create_shortcuts()
        register_uninstaller()
        
        print("\n" + "=" * 60)
        print("✓ Installation completed successfully!")
        print(f"✓ Application installed to: {INSTALL_DIR}")
        print("✓ Shortcuts created on Desktop and Start Menu")
        print("=" * 60)
        
    except PermissionError:
        print("\n✗ Error: This installer requires Administrator privileges")
        print("Please run as Administrator")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Installation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
