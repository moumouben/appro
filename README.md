# تطبيق إدارة التزويد (Supply Management Application)

**Application de Gestion d'Approvisionnement** | **Supply Management Application**

A comprehensive desktop application for managing supply chain operations, built with Python and PyQt6.

## 🎯 Features

✅ **Dashboard** - Real-time overview of inventory alerts and pending approvals  
✅ **Supplier Management** - Add, edit, and manage suppliers with contact information  
✅ **Article/Material Management** - Manage inventory with min/max stock levels and pricing  
✅ **Purchase Requests** - Create and approve purchase requests with status tracking  
✅ **Purchase Orders** - Generate purchase orders linked to suppliers  
✅ **Receipts Management** - Track incoming goods and quality checks  
✅ **Reports & Analytics** - Export inventory, movements, and supplier reports to Excel  
✅ **Multilingual Support** - Full support for Arabic (العربية), French (Français), and English  
✅ **Stock Movements** - Complete audit trail of all inventory movements  
✅ **Currency Support** - Pricing in Algerian Dinar (DZD)  

## 📋 System Requirements

- Python 3.8 or higher
- Windows/Mac/Linux
- SQLite3 (included with Python)

## 🚀 Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Initialize Sample Data (Optional)

```bash
python init_sample_data.py
```

This creates sample suppliers and articles for testing.

### 3. Run the Application

```bash
python main.py
```

## 📁 Project Structure

```
appro/
├── main.py                          # Application entry point
├── init_sample_data.py              # Initialize sample data
├── requirements.txt                 # Python dependencies
├── app_data.db                      # SQLite database (auto-created)
├── src/
│   ├── __init__.py
│   ├── database/
│   │   ├── __init__.py
│   │   └── db.py                   # Database operations
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py          # Main application window
│   │   ├── dashboard.py            # Dashboard widget
│   │   ├── suppliers.py            # Suppliers management
│   │   ├── articles.py             # Articles management
│   │   ├── purchase_requests.py    # Purchase requests
│   │   ├── purchase_orders.py      # Purchase orders
│   │   ├── receipts.py             # Receipts management
│   │   └── reports.py              # Reports & analytics
│   └── utils/
│       ├── __init__.py
│       └── localization.py         # Multilingual support
└── README.md
```

## 🗄️ Database Schema

### Tables

| Table | Purpose |
|-------|---------|
| `fournisseurs` | Supplier information |
| `articles` | Product/material catalog |
| `demandes_achat` | Purchase requests |
| `bons_commande` | Purchase orders |
| `details_bons` | Purchase order line items |
| `receptions` | Received goods tracking |
| `mouvement_stock` | Complete stock movement history |

## 📖 Usage Guide

### 1. **Suppliers Management**
- Click "Suppliers" in the sidebar
- Click "Add" to add a new supplier
- Fill in supplier details (name, address, phone, email, contact person)

### 2. **Articles Management**
- Click "Articles" in the sidebar
- Add articles with code, name, unit, min/max stock levels, and unit price
- Link articles to suppliers

### 3. **Purchase Requests**
- Create purchase requests when items are needed
- Track status: "En attente" → "Approuvée"
- Approve requests using the "Approve" button

### 4. **Purchase Orders**
- Convert approved requests into purchase orders
- Specify supplier, delivery date, and items with quantities
- Track order status through the system

### 5. **Receipts**
- Log received goods against purchase orders
- Record quantity received and quality checks
- Automatically updates inventory

### 6. **Reports**
- **Inventory Tab**: View complete inventory with stock levels and values
- **Movements Tab**: Track all stock movements with date filtering
- **Suppliers Tab**: View supplier performance and order history
- Export reports to Excel format

### 7. **Language Selection**
- Use the dropdown in the sidebar to switch between:
  - **العربية** (Arabic)
  - **Français** (French)
  - **English**

## 💾 Key Features Explained

### Dashboard
Shows real-time alerts for:
- Low stock items (below minimum threshold)
- Pending purchase order approvals
- Quick statistics

### Inventory Management
- Track current, minimum, and maximum stock levels
- Automatic alerts when stock falls below minimum
- Stock movement audit trail
- Cost tracking with unit prices

### Stock Movements
Complete history of all inventory changes:
- Type: Reception, Adjustment, Issue, etc.
- Quantity and date
- Reference number and notes

### Excel Export
Export data for:
- Inventory analysis
- Supplier performance review
- Audit and compliance

## 🔧 Configuration

### Database Location
By default, the database is created as `app_data.db` in the project root directory. You can change this by editing the `Database` class initialization in `src/database/db.py`.

### Stock Thresholds
Edit minimum and maximum stock levels for each article:
1. Go to Articles management
2. Edit the desired article
3. Adjust `stock_min` and `stock_max` values

## 🐛 Troubleshooting

**Issue**: "Module not found" error
- **Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

**Issue**: Database locked error
- **Solution**: Close any other instances of the application and restart

**Issue**: Arabic text not displaying correctly
- **Solution**: Ensure your system has proper Arabic font support

## 📞 Support

For feature requests or bug reports, please update the modules in the `src/ui/` directory.

## 📝 License

This application is provided as-is for supply chain management purposes.

---

**Version**: 1.0  
**Last Updated**: October 2025  
**Language Support**: Arabic, French, English  
**Currency**: Algerian Dinar (DZD)
