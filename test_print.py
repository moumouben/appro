"""
اختبار نظام الطباعة
Test Print System
"""

import sys
from PyQt6.QtWidgets import QApplication
from src.database.db import Database
from src.utils.print_service import PrintService

def test_print_service():
    """اختبار خدمة الطباعة"""
    
    print("=" * 60)
    print("اختبار نظام الطباعة")
    print("Testing Print System")
    print("=" * 60)
    print()
    
    # إنشاء تطبيق Qt
    app = QApplication(sys.argv)
    
    # الاتصال بقاعدة البيانات
    db = Database()
    
    # إنشاء خدمة الطباعة
    print_service = PrintService()
    
    # اختبار 1: تصدير تقرير الموردين إلى PDF
    print("📄 Test 1: Export Suppliers to PDF")
    suppliers = db.get_fournisseurs(actif_only=False)
    print(f"   Found {len(suppliers)} suppliers")
    
    headers = ['ID', 'Name', 'Address', 'Phone', 'Email', 'Contact', 'Active']
    data = []
    for supplier in suppliers:
        data.append([
            supplier['id'],
            supplier['nom'],
            supplier['adresse'] or '-',
            supplier['telephone'] or '-',
            supplier['email'] or '-',
            supplier['contact_person'] or '-',
            'Yes' if supplier['actif'] else 'No'
        ])
    
    try:
        result = print_service.export_to_pdf(
            "Suppliers Report",
            headers,
            data,
            filename="test_suppliers_report.pdf",
            show_dialog=False
        )

        if result:
            print("   ✅ Suppliers PDF created successfully!")
        else:
            print("   ❌ Failed to create Suppliers PDF")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print()
    
    # اختبار 2: تصدير تقرير المواد إلى PDF
    print("📦 Test 2: Export Articles to PDF")
    articles = db.get_articles(actif_only=False)
    print(f"   Found {len(articles)} articles")

    headers = ['Code', 'Name', 'Unit', 'Stock', 'Min', 'Max', 'Price', 'Total Price', 'Supplier']
    data = []
    total_value = 0

    for article in articles:
        prix_unitaire = article['prix_unitaire'] or 0
        stock_actuel = article['stock_actuel'] or 0
        prix_total = prix_unitaire * stock_actuel
        total_value += prix_total

        data.append([
            article['code'],
            article['nom'],
            article['unite'],
            stock_actuel,
            article['stock_min'],
            article['stock_max'],
            f"{prix_unitaire:.2f} DZD",
            f"{prix_total:.2f} DZD",
            article['fournisseur_nom'] or '-'
        ])

    # إضافة صف الإجمالي
    data.append([
        '',
        '',
        '',
        '',
        '',
        '',
        '<b>Total:</b>',
        f"<b>{total_value:.2f} DZD</b>",
        ''
    ])

    print(f"   Total inventory value: {total_value:.2f} DZD")

    result = print_service.export_to_pdf(
        "Articles Report",
        headers,
        data,
        filename="test_articles_report.pdf",
        show_dialog=False
    )

    if result:
        print("   ✅ Articles PDF created successfully!")
    else:
        print("   ❌ Failed to create Articles PDF")
    
    print()
    
    # اختبار 3: تصدير تقرير أوامر الشراء إلى PDF
    print("🛒 Test 3: Export Orders to PDF")
    orders = db.get_bons_commande()
    print(f"   Found {len(orders)} orders")
    
    headers = ['ID', 'Supplier', 'Date', 'Delivery', 'Status', 'Total']
    data = []
    for order in orders:
        data.append([
            order['id'],
            order['fournisseur_nom'],
            order['date_commande'],
            order['date_livraison_prevue'] or '-',
            order['statut'],
            f"{order['total']:.2f} {order.get('devise', 'DZD')}"
        ])
    
    result = print_service.export_to_pdf(
        "Purchase Orders Report",
        headers,
        data,
        filename="test_orders_report.pdf",
        show_dialog=False
    )
    
    if result:
        print("   ✅ Orders PDF created successfully!")
    else:
        print("   ❌ Failed to create Orders PDF")
    
    print()
    print("=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)
    print()
    print("📁 Check the following files:")
    print("   - test_suppliers_report.pdf")
    print("   - test_articles_report.pdf")
    print("   - test_orders_report.pdf")
    print()

if __name__ == "__main__":
    test_print_service()

