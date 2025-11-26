# Quick Backup System Guide

## ✅ What Was Fixed
The automatic backup system now correctly saves all data files to the backup folder when closing the application.

## 🚀 How to Use

### Automatic Backup on Exit
1. Close the application
2. Click **Yes** when prompted: "Would you like to create a backup of all data before closing?"
3. Wait for confirmation: "Data has been backed up successfully!"

### Backup Location
```
backups/auto_backup_YYYYMMDD/
```
Example: `backups/auto_backup_20251105/`

### Files Included (6 Excel files)
- ✅ **Suppliers** - All supplier information
- ✅ **Articles** - Inventory and stock data
- ✅ **PurchaseRequests** - Purchase request records
- ✅ **Orders** - Purchase order details
- ✅ **Receipts** - Goods receipt records
- ✅ **ServiceRequests** - Service request data

## 📊 Example Backup Structure
```
backups/
└── auto_backup_20251105/
    ├── Suppliers_20251105_111818.xlsx
    ├── Articles_20251105_111818.xlsx
    ├── PurchaseRequests_20251105_111818.xlsx
    ├── Orders_20251105_111818.xlsx
    ├── Receipts_20251105_111818.xlsx
    └── ServiceRequests_20251105_111818.xlsx
```

## 🔧 Manual Backup
From the menu: **File → Export → Toutes les données**

## 🔍 Verify Backup
1. Navigate to `backups/auto_backup_YYYYMMDD/`
2. Check for 6 Excel files
3. Open any file to verify data

## 📝 Technical Details
See `BACKUP_FIX_NOTES.md` for complete technical documentation.

---
**Version**: 2.0 | **Date**: 2025-11-05

