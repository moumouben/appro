import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

# Redirect stdout/stderr to files
sys.stdout = open('capture_stdout.log', 'w', encoding='utf-8')
sys.stderr = open('capture_stderr.log', 'w', encoding='utf-8')

from src.ui.main_window import MainWindow

app = QApplication(sys.argv)
window = MainWindow()
window.show()

# Give some time to render then capture
def capture_and_exit():
    try:
        pixmap = window.grab()
        pixmap.save('main_window_screenshot.png')
        print('Screenshot saved to main_window_screenshot.png')
    except Exception as e:
        print('Failed to capture screenshot:', e)
    finally:
        # Close the app
        app.quit()

QTimer.singleShot(1200, capture_and_exit)
app.exec()
print('Done')
