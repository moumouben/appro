#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3
import sys

# Fix console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def update_database():
    conn = sqlite3.connect('app_data.db')
    cursor = conn.cursor()
    
    # Add mouvements_stock table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mouvements_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('ENTREE', 'SORTIE')),
            article_id INTEGER NOT NULL,
            quantite INTEGER NOT NULL,
            motif TEXT,
            remarques TEXT,
            user_id INTEGER,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(article_id) REFERENCES articles(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Add vidange fields to vehicules table if they don't exist
    try:
        cursor.execute("ALTER TABLE vehicules ADD COLUMN km_dernier_vidange INTEGER DEFAULT 0")
        print("✓ Added km_dernier_vidange column")
    except sqlite3.OperationalError:
        print("km_dernier_vidange column already exists")
    
    try:
        cursor.execute("ALTER TABLE vehicules ADD COLUMN intervalle_vidange INTEGER DEFAULT 10000")
        print("✓ Added intervalle_vidange column")
    except sqlite3.OperationalError:
        print("intervalle_vidange column already exists")
    
    try:
        cursor.execute("ALTER TABLE vehicules ADD COLUMN date_dernier_vidange TIMESTAMP")
        print("✓ Added date_dernier_vidange column")
    except sqlite3.OperationalError:
        print("date_dernier_vidange column already exists")
    
    conn.commit()
    conn.close()
    
    print("\n✓ Database updated successfully!")

if __name__ == "__main__":
    update_database()
