import os
import glob
import openpyxl
import sys
# Ensure project root is in sys.path so 'src' can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db import Database
from src.utils.export_import import ExportImportManager


def find_file(dir, pattern):
    files = glob.glob(os.path.join(dir, pattern))
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def run():
    db = Database()
    manager = ExportImportManager(db)
    tmpdir = os.path.join(os.getcwd(), 'tmp_test_exports')
    os.makedirs(tmpdir, exist_ok=True)
    print('Using tmpdir:', tmpdir)

    # Prepare sample data for Orders
    # Ensure there is at least one supplier and one article
    supplier_id = db.add_fournisseur('Test Supplier', 'Addr', '000', 's@test.local', 'Contact')
    if not supplier_id:
        # Reuse existing supplier if present
        suppliers = db.get_fournisseurs(actif_only=False)
        found = next((s for s in suppliers if s['nom'] == 'Test Supplier'), None)
        supplier_id = found['id'] if found else None
    article_id = db.add_article('Test Article', 'TST-001', 'Pièce', 1, 100, 10.0, supplier_id, 'Sample')
    if not article_id:
        articles = db.get_articles(actif_only=False)
        found = next((a for a in articles if a['code'] == 'TST-001'), None)
        article_id = found['id'] if found else None
    # Create a purchase order
    detail = [(article_id, 2, 10.0)]
    bon_id = db.add_bon_commande(supplier_id, detail, None, 'Test order')
    assert bon_id, 'Failed to create order in DB for export test'

    # Orders
    ok = manager.export_orders(None, output_dir=tmpdir)
    assert ok, "Export orders function returned False"
    file = find_file(tmpdir, 'Orders_*.xlsx')
    assert file, "No Orders file created"
    wb = openpyxl.load_workbook(file, data_only=False)
    ws = wb.active

    headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
    assert 'Total' in headers or 'total' in [h.lower() for h in headers], "Orders header 'Total' not found"
    col_total = headers.index('Total') + 1 if 'Total' in headers else [h.lower() for h in headers].index('total') + 1

    # Validate numeric 'Total' column cells
    data_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if any(r)]
    assert len(data_rows) > 0, "No orders rows exported"
    for idx, _ in enumerate(data_rows, start=2):
        cell = ws.cell(row=idx, column=col_total)
        assert isinstance(cell.value, (int, float)), f'Orders total not numeric at row {idx}'
        assert '#,##0.00' in (str(cell.number_format)), f'Orders total number format incorrect at row {idx}'

    # Prepare receipts data: add a reception linked to the created bon
    conn = db.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO receptions (bon_commande_id, article_id, quantite_reçue, qualite_ok) VALUES (?, ?, ?, ?)', (bon_id, article_id, 2, 1))
        conn.commit()
    finally:
        conn.close()

    # Receipts
    ok = manager.export_receipts(None, output_dir=tmpdir)
    assert ok, "Export receipts function returned False"
    file = find_file(tmpdir, 'Receipts_*.xlsx')
    assert file, "No Receipts file created"
    wb = openpyxl.load_workbook(file, data_only=False)
    ws = wb.active

    headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
    assert 'Quantity Received' in headers or 'quantite reçue' in [h.lower() for h in headers], "Receipts header 'Quantity Received' not found"
    # Support potential localization of header
    if 'Quantity Received' in headers:
        col_qty = headers.index('Quantity Received') + 1
    else:
        # Search for a header that contains 'quantite'
        found = None
        for i, h in enumerate(headers):
            if isinstance(h, str) and 'quantite' in h.lower():
                found = i + 1
                break
        assert found, "Receipts quantity column not found"
        col_qty = found

    data_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if any(r)]
    assert len(data_rows) > 0, "No receipts rows exported"
    for idx, _ in enumerate(data_rows, start=2):
        cell = ws.cell(row=idx, column=col_qty)
        assert isinstance(cell.value, (int, float)), f'Receipts quantity not numeric at row {idx}'
        assert '0' in (str(cell.number_format)), f'Receipts quantity number format incorrect at row {idx}'

    print('EXPORT ORDERS/RECEIPTS VALIDATION: PASS')


if __name__ == '__main__':
    try:
        run()
        sys.exit(0)
    except AssertionError as e:
        print('EXPORT ORDERS/RECEIPTS VALIDATION: FAIL -', e)
        sys.exit(1)
    except Exception as ex:
        print('EXPORT ORDERS/RECEIPTS VALIDATION: ERROR -', ex)
        sys.exit(2)
