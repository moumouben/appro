# إصلاح نظام النسخ الاحتياطي التلقائي
# Automatic Backup System Fix

## المشكلة / Problem
عند إغلاق البرنامج، كان يتم إنشاء مجلد النسخ الاحتياطي في `backups/auto_backup_YYYYMMDD` لكن **لم يتم حفظ أي ملفات داخل المجلد**.

When closing the application, the backup folder `backups/auto_backup_YYYYMMDD` was created but **no files were saved inside it**.

## السبب / Root Cause
دالة `auto_save()` في ملف `src/utils/export_import.py` كانت تنشئ المجلد لكن لم تمرر مسار المجلد إلى دوال التصدير، مما أدى إلى حفظ الملفات في المجلد الرئيسي بدلاً من مجلد النسخ الاحتياطي.

The `auto_save()` function in `src/utils/export_import.py` was creating the folder but not passing the folder path to export functions, causing files to be saved in the root directory instead of the backup folder.

## الحل / Solution
تم تعديل جميع دوال التصدير لقبول معامل اختياري `output_dir`:
- `export_suppliers(parent_widget=None, output_dir=None)`
- `export_articles(parent_widget=None, output_dir=None)`
- `export_purchase_requests(parent_widget=None, output_dir=None)`
- `export_orders(parent_widget=None, output_dir=None)`
- `export_receipts(parent_widget=None, output_dir=None)`
- `export_service_requests(parent_widget=None, output_dir=None)`

All export functions were modified to accept an optional `output_dir` parameter.

تم تحديث دالة `auto_save()` لتمرير مسار مجلد النسخ الاحتياطي إلى جميع دوال التصدير.

The `auto_save()` function was updated to pass the backup folder path to all export functions.

## النتيجة / Result
✅ الآن عند إغلاق البرنامج واختيار "Yes" للنسخ الاحتياطي، سيتم حفظ جميع الملفات في:
```
backups/auto_backup_YYYYMMDD/
├── Suppliers_YYYYMMDD_HHMMSS.xlsx
├── Articles_YYYYMMDD_HHMMSS.xlsx
├── PurchaseRequests_YYYYMMDD_HHMMSS.xlsx
├── Orders_YYYYMMDD_HHMMSS.xlsx
├── Receipts_YYYYMMDD_HHMMSS.xlsx
└── ServiceRequests_YYYYMMDD_HHMMSS.xlsx
```

✅ Now when closing the application and choosing "Yes" for backup, all files will be saved in the backup folder with proper structure.

## الملفات المعدلة / Modified Files
- `src/utils/export_import.py` - تم تعديل 7 دوال (6 دوال تصدير + دالة auto_save)
  - إضافة معامل `output_dir` لجميع دوال التصدير
  - تحديث `auto_save()` لتمرير مسار المجلد
  - إصلاح `export_orders()` لاستخدام `get_bons_commande()` بدلاً من `get_commandes()`
  - إصلاح `export_receipts()` للاستعلام مباشرة من جدول `receptions`

## الاختبار / Testing
تم اختبار النظام بنجاح باستخدام `test_backup.py`:
```
✅ Backup folder exists: backups/auto_backup_20251105
📄 Files found: 6
   - Suppliers_YYYYMMDD_HHMMSS.xlsx
   - Articles_YYYYMMDD_HHMMSS.xlsx
   - PurchaseRequests_YYYYMMDD_HHMMSS.xlsx
   - Orders_YYYYMMDD_HHMMSS.xlsx
   - Receipts_YYYYMMDD_HHMMSS.xlsx
   - ServiceRequests_YYYYMMDD_HHMMSS.xlsx
```

## التاريخ / Date
2025-11-05

