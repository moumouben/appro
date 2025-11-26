import sys
import importlib
import types

# simulate shim mapping if PyQt6 not present
try:
    import PyQt6
    print('PyQt6 is installed: skipping shim')
except Exception:
    try:
        import PyQt5
        print('PyQt6 not installed but PyQt5 found: creating shim')
        pyqt6_pkg = types.ModuleType('PyQt6')
        sys.modules['PyQt6'] = pyqt6_pkg
        for sub in ('QtWidgets', 'QtCore', 'QtGui', 'QtPrintSupport'):
            mod5 = importlib.import_module('PyQt5.' + sub)
            fake_mod = types.ModuleType('PyQt6.' + sub)
            for attr in dir(mod5):
                try:
                    setattr(fake_mod, attr, getattr(mod5, attr))
                except Exception:
                    pass
            sys.modules['PyQt6.' + sub] = fake_mod
    except Exception:
        print("Neither PyQt6 nor PyQt5 are available; can't test shim")

try:
    from PyQt6.QtWidgets import QApplication, QLabel
    print('Imported QApplication from PyQt6.QtWidgets')
except Exception as e:
    print('Failed to import QApplication from PyQt6.QtWidgets:', e)
    sys.exit(1)

print('Compatibility shim test passed')

