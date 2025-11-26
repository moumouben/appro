import sys, os
# Ensure project root is in sys.path to import 'src' package
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.database.db import Database
from src.utils.export_import import ExportImportManager
import os

p = os.getcwd()
db = Database()
manager = ExportImportManager(db)

# Ensure there is at least one supplier and article
supplier_id = db.add_fournisseur('Dbg Supplier', 'Addr', '000', 's@dbg', 'Contact')
if not supplier_id:
    # Try to find existing supplier by name
    suppliers = db.get_fournisseurs(actif_only=False)
    for s in suppliers:
        if s['nom'] == 'Dbg Supplier':
            supplier_id = s['id']
            break
article_id = db.add_article('Dbg Article', 'DBG-001', 'Pièce', 1, 100, 10.0, supplier_id, 'Sample')
if not article_id:
    # Search for existing article
    articles = db.get_articles(actif_only=False)
    for a in articles:
        if a['code'] == 'DBG-001':
            article_id = a['id']
            break
# Create an order with one detail
details = [(article_id, 2, 10.0)]
bon_id = db.add_bon_commande(supplier_id, details, None, 'Dbg Order')
print('Created order id', bon_id)

try:
    orders = db.get_bons_commande()
    print('Orders from db.get_bons_commande():', len(orders))
    for o in orders:
        try:
            print(dict(o))
        except Exception:
            print(list(o))
    ok = manager.export_orders(None, output_dir=p)
    print('Export orders returned:', ok)
except Exception as e:
    import traceback
    print('Exception during export_orders:', e)
    traceback.print_exc()
