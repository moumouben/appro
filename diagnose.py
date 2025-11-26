import os
from pathlib import Path

def check_logs():
    appdata = os.getenv('APPDATA')
    base_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT' if appdata else (Path.home() / '.ETUSAT_APPROVISIONNEMENT')
    print(f"Checking log directory: {base_dir}")
    
    error_log_path = base_dir / "error_log.txt"
    if error_log_path.exists():
        print(f"Found error log at: {error_log_path}")
        print("="*50)
        try:
            with open(error_log_path, "r", encoding="utf-8") as f:
                print(f.read())
        except Exception as e:
            print(f"Could not read log file: {e}")
        print("="*50)
    else:
        print("No error log file found.")

if __name__ == "__main__":
    check_logs()
