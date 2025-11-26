# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Spec File for etusat approvisionnement
This creates a standalone executable with all dependencies
"""

import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all data files from packages
datas = []
datas += collect_data_files('PyQt6')
datas += collect_data_files('matplotlib')
datas += collect_data_files('reportlab')

# Add application data files
datas += [
    ('src', 'src'),
    ('LOGO ETUSAT 2022 01.ico', '.'),
    ('LOGO ETUSAT 2022 01.png', '.'),
    ('LICENSE.txt', '.'),
    ('README.md', '.'),
    ('CREDITS.txt', '.'),
]

# Collect hidden imports
hiddenimports = []
hiddenimports += collect_submodules('PyQt6')
hiddenimports += collect_submodules('matplotlib')
hiddenimports += collect_submodules('reportlab')
hiddenimports += collect_submodules('openpyxl')
hiddenimports += collect_submodules('pandas')
hiddenimports += collect_submodules('numpy')
hiddenimports += [
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.QtPrintSupport',
    'sqlite3',
    'datetime',
    'hashlib',
    'json',
    'csv',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'test',
        'unittest',
        'distutils',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='etusat_approvisionnement',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='LOGO ETUSAT 2022 01.ico',  # Application icon
    version_file=None,
)

