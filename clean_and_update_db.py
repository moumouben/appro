#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import os
from pathlib import Path

def clean_and_update_database():
    """مسح البيانات من الجداول المحددة وإضافة عمود fournisseur"""
    
    # الحصول على مسار قاعدة البيانات
    appdata = os.getenv('APPDATA')
    if appdata:
        db_path = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT' / 'app_data.db'
    else:
        db_path = Path('app_data.db')
    
    if not db_path.exists():
        print(f"❌ قاعدة البيانات غير موجودة في: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("Starting database cleanup...")
        
        # 1. مسح البيانات من جدول demandes_service
        cursor.execute("DELETE FROM demandes_service")
        deleted_services = cursor.rowcount
        print(f"Deleted {deleted_services} records from demandes_service table")
        
        # 2. مسح البيانات من جدول mouvements_stock
        cursor.execute("DELETE FROM mouvements_stock")
        deleted_movements = cursor.rowcount
        print(f"Deleted {deleted_movements} records from mouvements_stock table")
        
        # 3. التحقق من وجود عمود fournisseur_id في جدول mouvements_stock
        cursor.execute("PRAGMA table_info(mouvements_stock)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'fournisseur_id' not in columns:
            # إضافة عمود fournisseur_id
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN fournisseur_id INTEGER")
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN fournisseur_nom TEXT")
            print("Added fournisseur_id and fournisseur_nom columns to mouvements_stock table")
        else:
            print("fournisseur_id column already exists in mouvements_stock table")
        
        # 4. التحقق من وجود عمود fournisseur_id في جدول demandes_service
        cursor.execute("PRAGMA table_info(demandes_service)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'fournisseur_id' not in columns:
            # إضافة عمود fournisseur_id
            cursor.execute("ALTER TABLE demandes_service ADD COLUMN fournisseur_id INTEGER")
            cursor.execute("ALTER TABLE demandes_service ADD COLUMN fournisseur_nom TEXT")
            print("Added fournisseur_id and fournisseur_nom columns to demandes_service table")
        else:
            print("fournisseur_id column already exists in demandes_service table")
        
        # 5. إعادة تعيين AUTO_INCREMENT للجداول
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='demandes_service'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='mouvements_stock'")
        print("Reset table auto-increment IDs")
        
        # حفظ التغييرات
        conn.commit()
        print("All changes saved successfully")
        
        # عرض إحصائيات الجداول
        cursor.execute("SELECT COUNT(*) FROM demandes_service")
        service_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM mouvements_stock")
        movement_count = cursor.fetchone()[0]
        
        print(f"\n📊 إحصائيات الجداول بعد التنظيف:")
        print(f"   - demandes_service: {service_count} سجل")
        print(f"   - mouvements_stock: {movement_count} سجل")
        
        conn.close()
        print("\n🎉 تم تنظيف وتحديث قاعدة البيانات بنجاح!")
        return True
        
    except Exception as e:
        print(f"❌ خطأ في تنظيف قاعدة البيانات: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🗃️  تنظيف وتحديث قاعدة البيانات")
    print("=" * 50)
    
    success = clean_and_update_database()
    
    if success:
        print("\n✅ العملية مكتملة بنجاح!")
        print("يمكنك الآن تشغيل التطبيق باستخدام: python main.py")
    else:
        print("\n❌ فشلت العملية!")
    
    print("=" * 50)