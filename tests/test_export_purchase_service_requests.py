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

    # Prepare minimal data for purchase requests
    supplier_id = db.add_fournisseur('PR Supplier', 'Addr', '000', 'pr@test.local', 'Contact')
    if not supplier_id:
        suppliers = db.get_fournisseurs(actif_only=False)
        supplier_id = next((s['id'] for s in suppliers if s['nom'] == 'PR Supplier'), None)
    article_id = db.add_article('PR Article', 'PR-001', 'Pièce', 1, 100, 5.0, supplier_id, 'Sample')
    if not article_id:
        articles = db.get_articles(actif_only=False)
        article_id = next((a['id'] for a in articles if a['code'] == 'PR-001'), None)

    # Insert a purchase request
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO demandes_achat (article_id, quantite, demandeur, notes, statut) VALUES (?, ?, ?, ?, ?)', (article_id, 3, 'Tester', 'Notes', 'En attente'))
    conn.commit()
    conn.close()

    ok = manager.export_purchase_requests(None, output_dir=tmpdir)
    assert ok, "Export purchase requests function returned False"

    file = find_file(tmpdir, 'PurchaseRequests_*.xlsx')
    assert file, "No PurchaseRequests file created"
    wb = openpyxl.load_workbook(file, data_only=False)
    ws = wb.active

    headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
    assert 'Quantity' in headers or 'quantité' in [h.lower() for h in headers], "Quantity header not found"
    if 'Quantity' in headers:
        col_qty = headers.index('Quantity') + 1
    else:
        col_qty = next(i+1 for i,h in enumerate(headers) if isinstance(h,str) and 'quantite' in h.lower())

    data_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if any(r)]
    assert len(data_rows) > 0, "No purchase request rows exported"
    for idx, _ in enumerate(data_rows, start=2):
        cell = ws.cell(row=idx, column=col_qty)
        assert isinstance(cell.value, (int, float)), f'Purchase request quantity not numeric at row {idx}'

    # Prepare minimal data for service requests
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO demandes_service (titre, description, demandeur, fournisseur_id, fournisseur_nom, priorite, notes, statut) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', ('SrvReport', 'Desc', 'Tester', supplier_id, 'PR Supplier', 'Normale', 'Notes', 'En attente'))
    conn.commit()
    conn.close()

    ok = manager.export_service_requests(None, output_dir=tmpdir)
    assert ok, "Export service requests function returned False"

    file = find_file(tmpdir, 'ServiceRequests_*.xlsx')
    assert file, "No ServiceRequests file created"
    wb = openpyxl.load_workbook(file, data_only=False)
    ws = wb.active

    headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
    assert 'Title' in headers or 'Titre' in headers or 'title' in [h.lower() for h in headers], "Service requests 'Title' header not found"

    data_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if any(r)]
    assert len(data_rows) > 0, "No service request rows exported"

    print('EXPORT PURCHASE/SERVICE REQUESTS VALIDATION: PASS')


if __name__ == '__main__':
    try:
        run()
        sys.exit(0)
    except AssertionError as e:
        print('EXPORT PURCHASE/SERVICE REQUESTS VALIDATION: FAIL -', e)
        sys.exit(1)
    except Exception as ex:
        print('EXPORT PURCHASE/SERVICE REQUESTS VALIDATION: ERROR -', ex)
        sys.exit(2)
