# Windows 7/8 Compatibility Guide

This project targets modern Windows (10/11) with PyQt6, but also supports Windows 7/8 using the legacy PyQt5 build.

## Summary
- Modern build (Windows 10/11): use `requirements.txt` (PyQt6).
- Legacy build (Windows 7/8): use `requirements_legacy.txt` (PyQt5) and the `build_legacy.bat` script.

## Steps to run on Windows 7/8 (recommended)
1. Use a suitable Python version (3.8 or 3.9 recommended).
2. Create a venv and install legacy requirements:
   ```powershell
   python -m venv .venv_legacy
   & .\.venv_legacy\Scripts\Activate.ps1
   pip install -U pip
   pip install -r requirements_legacy.txt
   ```
3. Run basic smoke test:
   ```powershell
   & .\.venv_legacy\Scripts\Activate.ps1
   python .\scripts\legacy_smoke_test.py
   ```

## Packaging a single EXE for Windows 7/8
- Use `build_pyinstaller_legacy.bat` which bundles the app into one EXE using PyInstaller and attempts to include the Qt `platforms` plugin folder.
- Example:
  - Open PowerShell, activate the `.venv_legacy` created above, then run:
    ```powershell
    call build_pyinstaller_legacy.bat .venv_legacy
    ```
- If GUI fails to initialize (common symptom: "qt.qpa.plugin: Could not find the Qt platform plugin \"windows\""), ensure the `platforms\qwindows.dll` exists in the same folder as the EXE.

## Limitations / Notes
- Not every Qt6 feature is available in PyQt5; if the UI uses Qt6-only APIs, tests or minor adjustments may be needed.
- The shim provided (`src/utils/pyqt_compat.py`) helps map many imports from `PyQt6` to `PyQt5` but is not exhaustive.
- Test thoroughly on Windows 7 and 8 in a VM (screenshot and export validation are recommended).

## Troubleshooting
- If you see `ImportError`, inspect `app_console.log` for missing modules.
- If the GUI shows but fails with plugin errors, ensure `qwindows.dll` is included via `--add-data` in PyInstaller or copied next to the EXE.

