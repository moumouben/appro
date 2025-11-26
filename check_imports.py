import sys
print("Testing imports...")
try:
    import PyQt6
    print("PyQt6 imported")
    from PyQt6.QtWidgets import QApplication
    print("QApplication imported")
except Exception as e:
    print(f"Import failed: {e}")
