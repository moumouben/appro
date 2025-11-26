#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import shutil
import subprocess
from pathlib import Path

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def build_setup_exe():
    """
    Build setup.exe using PyInstaller with a professional installer interface
    """
    
    print("="*70)
    print("Building etusat approvisionnement Setup.exe")
    print("="*70)
    
    # Create the main setup script
    setup_script = r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro\setup_main.py'
    
    setup_code = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import shutil
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QProgressBar, QMessageBox, QFrame, QCheckBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor, QLinearGradient, QPalette

class InstallThread(QThread):
    progress_updated = pyqtSignal(int, str)
    install_finished = pyqtSignal(bool, str)
    
    def __init__(self, desktop_shortcut):
        super().__init__()
        self.desktop_shortcut = desktop_shortcut
    
    def run(self):
        try:
            app_data = os.path.expandvars(r'%APPDATA%')
            install_dir = os.path.join(app_data, 'etusat approvisionnement')
            
            self.progress_updated.emit(10, "Creating directories...")
            os.makedirs(install_dir, exist_ok=True)
            
            source_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
            
            self.progress_updated.emit(30, "Copying application files...")
            # For bundled app, files are in the same directory
            if os.path.exists(os.path.join(source_dir, 'etusat_approvisionnement.exe')):
                shutil.copy2(
                    os.path.join(source_dir, 'etusat_approvisionnement.exe'),
                    os.path.join(install_dir, 'etusat_approvisionnement.exe')
                )
            
            self.progress_updated.emit(50, "Creating shortcuts...")
            
            if self.desktop_shortcut:
                desktop = os.path.expandvars(r'%USERPROFILE%\Desktop')
                shortcut_path = os.path.join(desktop, 'etusat approvisionnement.lnk')
                
                import win32com.client
                shell = win32com.client.Dispatch("WScript.Shell")
                shortcut = shell.CreateShortCut(shortcut_path)
                shortcut.TargetPath = os.path.join(install_dir, 'etusat_approvisionnement.exe')
                shortcut.WorkingDirectory = install_dir
                shortcut.Description = 'etusat approvisionnement - Supply Management System'
                shortcut.save()
            
            self.progress_updated.emit(80, "Creating Start Menu entries...")
            
            start_menu = os.path.expandvars(r'%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\etusat approvisionnement')
            os.makedirs(start_menu, exist_ok=True)
            
            self.progress_updated.emit(100, "Installation completed!")
            self.install_finished.emit(True, install_dir)
            
        except Exception as e:
            self.install_finished.emit(False, str(e))

class SetupWizard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("etusat approvisionnement Setup")
        self.setGeometry(300, 100, 600, 500)
        self.setMinimumWidth(600)
        self.install_thread = None
        self.setup_ui()
    
    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main layout
        layout = QVBoxLayout(central)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 #6366f1,
                                          stop:1 #10b981);
                border-radius: 10px;
                padding: 20px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        
        title = QLabel("📊 etusat approvisionnement Setup Wizard")
        title.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("v2.1.0 - Supply Management System")
        subtitle.setFont(QFont('Segoe UI', 11))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header_frame)
        
        # Info text
        info = QLabel(
            "This wizard will guide you through the installation of "
            "etusat approvisionnement.\\n\\n"
            "Click 'Install' to proceed with the installation."
        )
        info.setFont(QFont('Segoe UI', 11))
        info.setStyleSheet("color: #1f2937;")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        # Desktop shortcut checkbox
        self.desktop_cb = QCheckBox("Create desktop shortcut")
        self.desktop_cb.setChecked(True)
        self.desktop_cb.setFont(QFont('Segoe UI', 10))
        layout.addWidget(self.desktop_cb)
        
        # Progress bar (initially hidden)
        self.progress = QProgressBar()
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid #e5e7eb;
                border-radius: 5px;
                text-align: center;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #10b981;
                border-radius: 3px;
            }
        """)
        self.progress.hide()
        layout.addWidget(self.progress)
        
        # Status label
        self.status_label = QLabel("Ready to install")
        self.status_label.setFont(QFont('Segoe UI', 10))
        self.status_label.setStyleSheet("color: #6b7280;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.install_btn = QPushButton("Install")
        self.install_btn.setMinimumWidth(120)
        self.install_btn.setMinimumHeight(40)
        self.install_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        self.install_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #047857;
            }
        """)
        self.install_btn.clicked.connect(self.start_install)
        button_layout.addWidget(self.install_btn)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setMinimumWidth(120)
        self.cancel_btn.setMinimumHeight(40)
        self.cancel_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dc2626;
            }
            QPushButton:pressed {
                background-color: #b91c1c;
            }
        """)
        self.cancel_btn.clicked.connect(self.close)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def start_install(self):
        self.install_btn.setEnabled(False)
        self.cancel_btn.setEnabled(False)
        self.desktop_cb.setEnabled(False)
        
        self.progress.show()
        self.status_label.setText("Installing...")
        
        self.install_thread = InstallThread(self.desktop_cb.isChecked())
        self.install_thread.progress_updated.connect(self.on_progress)
        self.install_thread.install_finished.connect(self.on_install_finished)
        self.install_thread.start()
    
    def on_progress(self, value, message):
        self.progress.setValue(value)
        self.status_label.setText(message)
    
    def on_install_finished(self, success, message):
        if success:
            QMessageBox.information(
                self,
                "Installation Complete",
                f"Installation completed successfully!\\n\\n"
                f"Application installed to:\\n{message}\\n\\n"
                f"You can now launch the application from your Desktop or Start Menu."
            )
            self.close()
        else:
            QMessageBox.critical(
                self,
                "Installation Failed",
                f"Installation failed:\\n{message}"
            )
            self.install_btn.setEnabled(True)
            self.cancel_btn.setEnabled(True)
            self.desktop_cb.setEnabled(True)
            self.progress.hide()
            self.status_label.setText("Installation failed")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    wizard = SetupWizard()
    wizard.show()
    sys.exit(app.exec())
'''
    
    # Write the setup script
    with open(setup_script, 'w', encoding='utf-8') as f:
        f.write(setup_code)
    
    print(f"✓ Setup script created: {setup_script}")
    
    # Build setup.exe using PyInstaller
    print("\nBuilding setup.exe...")
    cmd = [
        sys.executable,
        '-m',
        'PyInstaller',
        '--onefile',
        '--windowed',
        '--name=etusat_approvisionnement_setup',
        '--icon=icon.ico' if os.path.exists(r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro\icon.ico') else '',
        setup_script
    ]
    
    # Remove empty icon parameter
    cmd = [c for c in cmd if c]
    
    print(f"Command: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro')
    
    if result.returncode == 0:
        # Rename setup.exe
        old_exe = r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro\dist\etusat_approvisionnement_setup.exe'
        new_exe = r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro\dist\setup.exe'
        
        if os.path.exists(old_exe):
            if os.path.exists(new_exe):
                os.remove(new_exe)
            shutil.move(old_exe, new_exe)
            
            size_mb = os.path.getsize(new_exe) / (1024 * 1024)
            print(f"\n✓ Setup.exe created successfully!")
            print(f"✓ Location: {new_exe}")
            print(f"✓ Size: {size_mb:.1f} MB")
        else:
            print(f"✗ Failed to locate built executable")
    else:
        print(f"✗ Build failed with exit code: {result.returncode}")

if __name__ == '__main__':
    build_setup_exe()
