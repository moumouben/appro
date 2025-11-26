Release v2.1.1 - Improvements and fixes

Key changes
- Fix Excel export: Ensure `Unit Price` and `Price Total` are numeric and properly formatted for Articles; add a `TOTAL` label in the `Name` column.
- Fix Excel export: `Total` column numeric and format for Orders and Receipt quantities.
- Enhanced `PrintService` HTML generator to detect numeric/currency values and align them to the right, even when wrapped in HTML tags like `<b>`.
- Improved PyQt compatibility shim (`src/utils/pyqt_compat.py`) to map common Qt attributes when either PyQt6 or PyQt5 is present.
- Replaced `.get()` usage on `sqlite3.Row` objects with safe indexing or dictionary conversion where needed (fixes runtime AttributeErrors).
- Added smoke & diagnostic scripts for Qt shim and multiple export tests for validation.
- Added CI workflow to test both PyQt6 and PyQt5 environments and to build a Windows legacy EXE artifact.

Notes
- This release does not change the DB schema.
- The PyQt shim strives to provide compatibility, but further upstream differences may exist for some advanced Qt6 features.

Testing
- Project includes automated tests for the main data export paths and print HTML/ PDF export.
- CI runs the new tests and builds the legacy EXE for Windows.

How to validate locally
1. Activate venv
```
& .\.venv\Scripts\Activate.ps1
```
2. Run tests:
```
python tests/test_export_validation.py
python tests/test_export_orders_receipts.py
python tests/test_export_purchase_service_requests.py
python tests/test_print_service.py
python tests/test_export_pdf.py
python tests/test_pyqt_compat.py
```

Contributor notes
- For building legacy windows EXE, use: `build_pyinstaller_legacy.bat` after activating `.venv_legacy` with `requirements_legacy.txt`.
- CI includes a windows job which will create an EXE and upload as an artifact for manual inspection.

Changelog maintained by Team.