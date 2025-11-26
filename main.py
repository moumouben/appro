print("Init...")
import sys
import os
import traceback
from pathlib import Path

# Use dedicated pyqt_compat shim
try:
    from src.utils.pyqt_compat import ensure_pyqt
    ensure_pyqt()
except Exception:
    # If shim fails, imports will later raise appropriate errors
    pass

from PyQt6.QtWidgets import QApplication, QMessageBox

def log_error(error_msg, tb=None):
    try:
        appdata = os.getenv('APPDATA')
        base_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT' if appdata else (Path.home() / '.ETUSAT_APPROVISIONNEMENT')
        base_dir.mkdir(parents=True, exist_ok=True)
        error_log_path = base_dir / "error_log.txt"
        
        with open(error_log_path, "a", encoding="utf-8") as f:
            f.write(f"\n=== {os.path.basename(__file__)} Error Log ===\n")
            f.write(f"Time: {str(datetime.now())}\n")
            f.write(f"Error: {error_msg}\n")
            if tb:
                f.write(f"Traceback: {tb}\n")
            f.write("=" * 50 + "\n")
    except:
        pass

if __name__ == '__main__':
    print("Application starting...")
    try:
        from datetime import datetime
        app = QApplication(sys.argv)
        
        # Test database connection first
        try:
            from src.database.db import Database
            db = Database()
            log_error("Database initialized successfully")
        except Exception as db_error:
            log_error(f"Database error: {str(db_error)}", traceback.format_exc())
            QMessageBox.critical(None, "Database Error", f"Failed to initialize database:\n{str(db_error)}")
            sys.exit(1)
        
        # Show login dialog
        # BYPASS LOGIN FOR DEBUGGING
        print("Bypassing login...")
        current_user = {'id': 1, 'username': 'admin', 'full_name': 'Administrator', 'role': 'admin'}
        
        if True: # login_dialog.exec():
            # current_user = login_dialog.get_current_user()
            log_error(f"User logged in: {current_user}")
            
            try:
                from src.ui.main_window import MainWindow
                window = MainWindow()
                window.current_user = current_user
                window.show()
                log_error("Main window shown successfully")
                
                sys.exit(app.exec())
            except Exception as main_error:
                print(f"Main window error: {main_error}")
                traceback.print_exc()
                log_error(f"Main window error: {str(main_error)}", traceback.format_exc())
                QMessageBox.critical(None, "Main Window Error", f"Failed to show main window:\n{str(main_error)}")
                sys.exit(1)
        else:
            log_error("User cancelled login")
            sys.exit(0)
            
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        traceback.print_exc()
        log_error(f"General error: {str(e)}", traceback.format_exc())
        try:
            QMessageBox.critical(None, "Application Error", f"Application failed to start:\n{str(e)}")
        except:
            pass
        sys.exit(1)
