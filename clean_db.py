import sqlite3
import os
from pathlib import Path

def clean_database():
    appdata = os.getenv('APPDATA')
    if appdata:
        db_path = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT' / 'app_data.db'
    else:
        db_path = Path('app_data.db')
    
    if not db_path.exists():
        print(f"Database not found at: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("Starting database cleanup...")
        
        # Delete data from demandes_service
        cursor.execute("DELETE FROM demandes_service")
        deleted_services = cursor.rowcount
        print(f"Deleted {deleted_services} records from demandes_service")
        
        # Delete data from mouvements_stock
        cursor.execute("DELETE FROM mouvements_stock")
        deleted_movements = cursor.rowcount
        print(f"Deleted {deleted_movements} records from mouvements_stock")
        
        # Check if fournisseur_id exists in mouvements_stock
        cursor.execute("PRAGMA table_info(mouvements_stock)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'fournisseur_id' not in columns:
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN fournisseur_id INTEGER")
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN fournisseur_nom TEXT")
            print("Added fournisseur columns to mouvements_stock")
        else:
            print("fournisseur columns already exist in mouvements_stock")
        
        # Check if fournisseur_id exists in demandes_service
        cursor.execute("PRAGMA table_info(demandes_service)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'fournisseur_id' not in columns:
            cursor.execute("ALTER TABLE demandes_service ADD COLUMN fournisseur_id INTEGER")
            cursor.execute("ALTER TABLE demandes_service ADD COLUMN fournisseur_nom TEXT")
            print("Added fournisseur columns to demandes_service")
        else:
            print("fournisseur columns already exist in demandes_service")
        
        # Reset auto-increment
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='demandes_service'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='mouvements_stock'")
        
        conn.commit()
        print("Database cleanup completed successfully!")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    clean_database()