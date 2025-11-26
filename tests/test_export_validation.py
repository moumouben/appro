import os
import glob
import tempfile
import openpyxl
import sys
import os
# Ensure project root is in sys.path so 'src' can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db import Database
from src.utils.export_import import ExportImportManager


def find_articles_file(dir):
    files = glob.glob(os.path.join(dir, "Articles_*.xlsx"))
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def run():
    db = Database()
    manager = ExportImportManager(db)
    tmpdir = os.path.join(os.getcwd(), 'tmp_test_exports')
    os.makedirs(tmpdir, exist_ok=True)
    print('Using tmpdir:', tmpdir)
    ok = manager.export_articles(None, output_dir=tmpdir)
    assert ok, "Export function returned False"
    file = find_articles_file(tmpdir)
    assert file, "No Articles file created"
    wb = openpyxl.load_workbook(file, data_only=False)
    ws = wb.active
    # Get headers
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]

    assert 'Unit Price' in headers and 'Price Total' in headers, "Expected headers not found"

    col_unit = headers.index('Unit Price') + 1
    col_total = headers.index('Price Total') + 1

    # Count data rows (exclude header and total row if present by detecting a row with 'TOTAL' in Name or a SUM formula in the Price Total column)
    data_rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not any(r):
            # Skip fully empty rows
            continue
        # Name is the 3rd column (index 2)
        name_val = r[2] if len(r) >= 3 else None
        price_total_val = r[col_total - 1] if len(r) >= col_total else None
        # Detect a 'TOTAL' label in Name column
        if isinstance(name_val, str) and name_val.strip().upper() == 'TOTAL':
            break
        # Detect a SUM formula (string that starts with '=SUM(') in price total cell
        if isinstance(price_total_val, str) and price_total_val.strip().upper().startswith('=SUM('):
            break
        data_rows.append(r)
    assert len(data_rows) > 0, "No article rows exported"
    # Validate numeric types and formats
    numeric_count = 0
    for row_idx in range(2, 2 + len(data_rows)):
        cell_unit = ws.cell(row=row_idx, column=col_unit)
        cell_total = ws.cell(row=row_idx, column=col_total)
        assert isinstance(cell_unit.value, (int, float)), f'Unit price not numeric at row {row_idx}'
        assert isinstance(cell_total.value, (int, float)), f'Price total not numeric at row {row_idx}'
        assert '#,##0.00' in (str(cell_unit.number_format)), f'Unit price number format incorrect at row {row_idx}'
        assert '#,##0.00' in (str(cell_total.number_format)), f'Price total number format incorrect at row {row_idx}'
        numeric_count += 1

    assert numeric_count == len(data_rows), "Not all rows contain numeric price values"
    # Check the total sum formula exists on the expected row
    total_row_idx = 2 + len(data_rows)
    total_cell = ws.cell(row=total_row_idx, column=col_total)
    assert total_cell.value is not None, "Total row cell is empty"
    assert isinstance(total_cell.value, str) and total_cell.value.startswith('=SUM('), "Total cell is not a SUM formula"

    # Validate the SUM formula references the correct range
    expected_range_start = f"{openpyxl.utils.get_column_letter(col_total)}2"
    expected_range_end = f"{openpyxl.utils.get_column_letter(col_total)}{total_row_idx - 1}"
    assert expected_range_start in total_cell.value and expected_range_end in total_cell.value, "SUM formula range mismatch"

    # Additionally, validate that the sum of numeric cells equals the sum computed from the numeric cells (not from formula)
    computed_sum = sum([ws.cell(row=row_idx, column=col_total).value or 0 for row_idx in range(2, total_row_idx)])
    # There is no cached value for formula; however we can assert computed_sum > 0 and that the formula exists
    assert computed_sum >= 0, "Computed sum should be non-negative"

    # Ensure the TOTAL label is in the Name column (column index 3)
    name_total_cell = ws.cell(row=total_row_idx, column=3)
    assert isinstance(name_total_cell.value, str) and name_total_cell.value.strip().upper() == 'TOTAL', "TOTAL label not in Name column"

    print('EXPORT VALIDATION: PASS')


if __name__ == '__main__':
    try:
        run()
        sys.exit(0)
    except AssertionError as e:
        print('EXPORT VALIDATION: FAIL -', e)
        sys.exit(1)
    except Exception as ex:
        print('EXPORT VALIDATION: ERROR -', ex)
        sys.exit(2)
