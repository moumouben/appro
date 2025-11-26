import sqlite3
import os
from pathlib import Path

def fix_duplicate_articles():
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
        
        print("Checking for duplicate articles...")
        
        # Find duplicates by code
        cursor.execute('''
            SELECT code, COUNT(*) as count 
            FROM articles 
            WHERE actif = 1 
            GROUP BY code 
            HAVING COUNT(*) > 1
        ''')
        duplicate_codes = cursor.fetchall()
        
        if duplicate_codes:
            print(f"Found {len(duplicate_codes)} duplicate codes:")
            for code, count in duplicate_codes:
                print(f"  Code '{code}': {count} entries")
                
                # Keep only the first one, deactivate others
                cursor.execute('''
                    SELECT id FROM articles 
                    WHERE code = ? AND actif = 1 
                    ORDER BY id
                ''', (code,))
                ids = cursor.fetchall()
                
                # Keep first, deactivate others
                for i, (article_id,) in enumerate(ids):
                    if i > 0:  # Skip first one
                        cursor.execute('UPDATE articles SET actif = 0 WHERE id = ?', (article_id,))
                        print(f"    Deactivated article ID {article_id}")
        
        # Find duplicates by name
        cursor.execute('''
            SELECT nom, COUNT(*) as count 
            FROM articles 
            WHERE actif = 1 
            GROUP BY nom 
            HAVING COUNT(*) > 1
        ''')
        duplicate_names = cursor.fetchall()
        
        if duplicate_names:
            print(f"Found {len(duplicate_names)} duplicate names:")
            for nom, count in duplicate_names:
                print(f"  Name '{nom}': {count} entries")
                
                # Keep only the first one, deactivate others
                cursor.execute('''
                    SELECT id FROM articles 
                    WHERE nom = ? AND actif = 1 
                    ORDER BY id
                ''', (nom,))
                ids = cursor.fetchall()
                
                # Keep first, deactivate others
                for i, (article_id,) in enumerate(ids):
                    if i > 0:  # Skip first one
                        cursor.execute('UPDATE articles SET actif = 0 WHERE id = ?', (article_id,))
                        print(f"    Deactivated article ID {article_id}")
        
        conn.commit()
        
        # Show final count
        cursor.execute('SELECT COUNT(*) FROM articles WHERE actif = 1')
        active_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM articles WHERE actif = 0')
        inactive_count = cursor.fetchone()[0]
        
        print(f"\nFinal counts:")
        print(f"  Active articles: {active_count}")
        print(f"  Inactive articles: {inactive_count}")
        
        conn.close()
        print("Duplicate cleanup completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    fix_duplicate_articles()