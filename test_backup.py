"""
اختبار نظام النسخ الاحتياطي التلقائي
Test Automatic Backup System
"""

import os
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database.db import Database
from src.utils.export_import import ExportImportManager

def test_auto_backup():
    """Test the auto backup functionality"""
    print("=" * 60)
    print("اختبار نظام النسخ الاحتياطي التلقائي")
    print("Testing Automatic Backup System")
    print("=" * 60)
    
    # Initialize database and export manager
    db = Database()
    export_manager = ExportImportManager(db)
    
    # Get current date for backup folder
    timestamp = datetime.now().strftime('%Y%m%d')
    backup_dir = f'backups/auto_backup_{timestamp}'
    
    print(f"\n📁 Backup directory: {backup_dir}")
    
    # Run auto backup
    print("\n🔄 Running auto backup...")
    success = export_manager.auto_save()
    
    if success:
        print("✅ Auto backup completed successfully!")
        
        # Check if files were created
        print("\n📋 Checking backup files:")
        expected_files = [
            f"Suppliers_{datetime.now().strftime('%Y%m%d')}",
            f"Articles_{datetime.now().strftime('%Y%m%d')}",
            f"PurchaseRequests_{datetime.now().strftime('%Y%m%d')}",
            f"Orders_{datetime.now().strftime('%Y%m%d')}",
            f"Receipts_{datetime.now().strftime('%Y%m%d')}",
            f"ServiceRequests_{datetime.now().strftime('%Y%m%d')}"
        ]
        
        if os.path.exists(backup_dir):
            files = os.listdir(backup_dir)
            print(f"\n✅ Backup folder exists: {backup_dir}")
            print(f"📄 Files found: {len(files)}")
            
            for file in files:
                file_path = os.path.join(backup_dir, file)
                file_size = os.path.getsize(file_path)
                print(f"   - {file} ({file_size:,} bytes)")
            
            if len(files) >= 6:
                print("\n✅ All expected files were created!")
            else:
                print(f"\n⚠️ Warning: Expected at least 6 files, found {len(files)}")
        else:
            print(f"\n❌ Error: Backup folder not found: {backup_dir}")
    else:
        print("❌ Auto backup failed!")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_auto_backup()

