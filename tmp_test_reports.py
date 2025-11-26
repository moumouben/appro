from PyQt6.QtWidgets import QApplication
from src.ui.reports import ReportsWidget
from src.database.db import Database

app = QApplication([])
db = Database()
print('DB path:', db.db_path)
articles_active = db.get_articles()
articles_all = db.get_articles(actif_only=False)
print('Articles active count:', len(articles_active))
for a in articles_active:
    print(' - active:', a['id'], a['code'], a['nom'], a['stock_actuel'], a['prix_unitaire'], 'actif=' + str(a['actif']))
print('Articles all count:', len(articles_all))
for a in articles_all:
    print(' - all:   ', a['id'], a['code'], a['nom'], a['stock_actuel'], a['prix_unitaire'], 'actif=' + str(a['actif']))

widget = ReportsWidget(db)
widget.include_inactive_checkbox.setChecked(True)
widget.load_inventory_data()
print('Inventory table rows:', widget.inventory_table.rowCount())
for row in range(widget.inventory_table.rowCount()):
    unit_item = widget.inventory_table.item(row, 6)
    total_item = widget.inventory_table.item(row, 7)
    if unit_item:
        print('Row', row, 'unit:', unit_item.text())
    if total_item:
        print('Row', row, 'total:', total_item.text())
print('Done')
