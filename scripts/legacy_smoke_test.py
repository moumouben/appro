"""
A simple smoke test to verify that the application can import PyQt6 namespace (via shim to PyQt5) and instantiate QApplication and the MainWindow.
Run in a legacy venv (with PyQt5 installed) or modern venv (with PyQt6 installed).
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.utils.pyqt_compat import ensure_pyqt
ensure_pyqt()

try:
    from PyQt6.QtWidgets import QApplication
    from src.ui.main_window import MainWindow
    print('Imports OK')
except Exception as e:
    print('Import failed:', e)
    sys.exit(1)

if __name__ == '__main__':
    try:
        app = QApplication(sys.argv)
        w = MainWindow()
        print('MainWindow instance created')
        w.close()
        print('Smoke test passed')
        sys.exit(0)
    except Exception as e:
        print('Smoke test failed:', e)
        sys.exit(2)
