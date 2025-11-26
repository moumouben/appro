import sqlite3
import os
from pathlib import Path

def check_database():
    appdata = os.getenv('APPDATA')
    if appdata:
        db_path = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT' / 'app_data.db'
    else:
        db_path = Path('app_data.db')
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("=== Articles Table ===")
        cursor.execute('SELECT id, nom, code, actif FROM articles ORDER BY id')
        articles = cursor.fetchall()
        
        for article in articles:
            print(f"ID: {article[0]}, Name: {article[1]}, Code: {article[2]}, Active: {article[3]}")
        
        print(f"\nTotal articles: {len(articles)}")
        
        # Check for any remaining duplicates
        cursor.execute('SELECT code, COUNT(*) FROM articles GROUP BY code HAVING COUNT(*) > 1')
        duplicates = cursor.fetchall()
        
        if duplicates:
            print("\nDuplicate codes found:")
            for code, count in duplicates:
                print(f"  {code}: {count} times")
        else:
            print("\nNo duplicate codes found")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_database()