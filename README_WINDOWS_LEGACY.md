Windows Legacy Support (7/8/10/11)

Overview:
This repository supports modern Windows 10/11 with PyQt6 and Python 3.13.
For legacy Windows versions (Windows 7 and 8), use the `PyQt5` build to improve compatibility.

Steps to create a legacy-compatible environment and run the app:
1. Ensure Python 3.8 or 3.9 is installed (recommended) on target machine.
2. Use the included `build_legacy.bat` script to create a venv and install legacy requirements.

Windows-specific Notes:
- Install Microsoft Visual C++ Redistributable for Visual Studio 2015-2019 (x64 and x86) if the installer complains.
- For PyQt5, QPA plugins may be needed (Qt platform plugins) — for portable builds, bundle the `platforms` folder (e.g. qwindows.dll).

Known Limitations:
- Not all PyQt6-only features are present in PyQt5; a compatibility shim is provided to adapt basic imports and most enum constants.
- Some advanced UI effects may not be identical under PyQt5.

Creating an installer for Windows 7/8:
- Use `build_msi.bat` or `installer.wxs` as starting point; ensure the runtime used is the legacy venv with PyQt5.
- If distributing to users without Python installed, create a bundle with a Python executable (pyinstaller/briefcase or MSI bundling).

Testing:
- Use `build_legacy.bat`, activate `.venv_legacy`, and run `python main.py`.
- Test exports (Excel/PDF) and printing on the target OS.

If you want, I can:
- Create an automated test VM to validate the app on Windows 7/8,
- Add a branch `pyqt5_legacy` with pinned packages and CI to validate imports,
- Or create a PyInstaller-based EXE bundle that includes runtime and Qt plugins for each OS.

Packaging notes:
- When using PyInstaller, include the Qt platform plugin (`platforms\qwindows.dll`) placed in `platforms` folder next to the EXE. If missing, you may see errors like "qt.qpa.plugin: Could not find the Qt platform plugin \"windows\" in \"\"".
- Example pyinstaller command (legacy venv active):
	pyinstaller --noconfirm --onefile --name etusat_appro_legacy.exe main.py
	then copy the platform plugins into the dist folder or use the `--add-data` option to include them automatically.

Choose how you prefer to proceed and I will implement the next steps.
