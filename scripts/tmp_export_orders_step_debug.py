import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.database.db import Database
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime

p = os.getcwd()
db = Database()

orders = db.get_bons_commande()
print('Orders count:', len(orders))
try:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Orders'
    headers = ['ID', 'Supplier', 'Date', 'Delivery Date', 'Status', 'Total', 'Currency', 'Notes']
    ws.append(headers)
    print('Header appended')
    for col, header in enumerate(headers, 1):
        try:
            cell = ws.cell(row=1, column=col)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='FF6366f1', end_color='FF6366f1', fill_type='solid')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
        except Exception as e:
            print('Error setting header format for col', col, '->', e)
            raise
    print('Header formatting OK')
    total_amount = 0
    row_idx = 2
    for order in orders:
        try:
            print('Write row', row_idx, 'order id', order['id'])
            ws.cell(row=row_idx, column=1).value = order['id']
            ws.cell(row=row_idx, column=2).value = order['fournisseur_nom']
            ws.cell(row=row_idx, column=3).value = order['date_commande']
            ws.cell(row=row_idx, column=4).value = order['date_livraison_prevue']
            ws.cell(row=row_idx, column=5).value = order['statut']
            ws.cell(row=row_idx, column=6).value = order['total']
            ws.cell(row=row_idx, column=7).value = order['devise'] if order['devise'] else 'DZD'
            ws.cell(row=row_idx, column=8).value = order['notes']
            total_amount += order['total'] if order['total'] else 0
            row_idx += 1
        except Exception as e:
            try:
                order_id_print = order['id']
            except Exception:
                order_id_print = '<no id>'
            print('Error writing order row', order_id_print, '->', e)
            raise
    print('All rows written. total amount=', total_amount)
    for col in range(1, len(headers) + 1):
        try:
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18
        except Exception as e:
            print('Error setting column dimension for', col, '->', e)
            raise
    print('Column widths set')

    filename = f"Orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filename = os.path.join(p, filename)
    print('Saving to', filename)
    try:
        wb.save(filename)
    except Exception as e:
        print('Error while saving workbook->', e)
        raise
    print('Saved')
except Exception as e:
    import traceback
    print('Exception in export step debug:', e)
    traceback.print_exc()
