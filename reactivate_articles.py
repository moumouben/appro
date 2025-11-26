import sqlite3
import os
from pathlib import Path

def reactivate_articles():
    appdata = os.getenv('APPDATA')
    if appdata:
        db_path = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT' / 'app_data.db'
    else:
        db_path = Path('app_data.db')
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Reactivate all articles
        cursor.execute('UPDATE articles SET actif = 1')
        updated_count = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        print(f"Reactivated {updated_count} articles")
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    reactivate_articles()