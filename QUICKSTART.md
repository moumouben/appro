# Quick Start Guide

## Installation (2 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Initialize sample data (optional but recommended)
python init_sample_data.py

# 3. Run the app
python main.py
```

## First Steps

### 1. Change Language
- Use the dropdown at the top of the sidebar to select your language
- Options: العربية (Arabic), Français (French), English

### 2. Add Your First Supplier
- Click **"Suppliers"** → **"Add"**
- Fill in: Name, Address, Phone, Email, Contact Person
- Click **"Save"**

### 3. Add Your First Article
- Click **"Articles"** → **"Add"**
- Fill in:
  - Code: `ART001`
  - Name: Your product name
  - Unit: Pièce (or another unit)
  - Min Stock: 10
  - Max Stock: 100
  - Unit Price: Enter in DZD
  - Supplier: Select from dropdown
- Click **"Save"**

### 4. Create a Purchase Request
- Click **"Purchase Requests"** → **"Add"**
- Select article and quantity
- Enter requester name
- Click **"Save"**

### 5. Create a Purchase Order
- Click **"Purchase Orders"** → **"Add"**
- Select supplier
- Add articles with quantities and prices
- Set delivery date
- Click **"Save"**

### 6. Receive Goods
- Click **"Receipts"** → **"Add"**
- Select purchase order and article
- Enter quantity received
- Mark quality as OK/NOK
- Click **"Save"**
- **Stock is automatically updated!**

### 7. View Reports
- Click **"Reports"** tab
- View inventory, stock movements, or supplier performance
- Click **"Export"** to download as Excel file

## Dashboard Overview

The **Dashboard** shows:
- 🚨 **Low Stock Alerts** - Items below minimum threshold
- ⏳ **Pending Approvals** - Orders waiting to be confirmed

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Switch Language | Language dropdown |
| View Dashboard | Click sidebar button |
| Logout | Logout button |

## Sample Data Included

If you ran `init_sample_data.py`, you have:
- **4 sample suppliers** from different cities
- **8 sample articles** with realistic stock levels
- **Pre-configured stock movements**

You can start testing immediately!

## Common Tasks

**Low stock detected?**
1. Go to Dashboard → Low Stock Alert
2. Create a Purchase Request
3. Convert to Purchase Order
4. Receive goods when they arrive

**Need to export data?**
1. Go to Reports
2. Choose tab: Inventory, Movements, or Suppliers
3. Click "Export"
4. Excel file is downloaded

**Audit stock movements?**
1. Go to Reports → Movements tab
2. Filter by date range and article
3. View complete history
4. Export for records

## Tips & Tricks

✅ Always set realistic Min/Max stock levels for each article
✅ Use meaningful article codes for easy reference
✅ Check Dashboard daily for low stock alerts
✅ Export monthly reports for inventory reconciliation
✅ Keep supplier contact info updated

---

**Need help?** Check the full README.md for detailed documentation.
