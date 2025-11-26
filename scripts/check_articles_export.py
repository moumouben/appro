import os
import glob
import openpyxl
from pathlib import Path

p = Path('.') / 'tmp_test_exports'
files = sorted(p.glob('Articles_*.xlsx'))
print('Files found:', len(files))
if not files:
    raise SystemExit('No export files found')

file = files[-1]
print('Using file:', file)
wb = openpyxl.load_workbook(file, data_only=False)
ws = wb.active

headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
print('Headers:', headers)
col_unit = headers.index('Unit Price') + 1
col_total = headers.index('Price Total') + 1

print('Unit column:', col_unit, 'Total column:', col_total)

for row_idx, r in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
    # stop at total row if we find formula in total cell
    unit_cell = ws.cell(row=row_idx, column=col_unit)
    total_cell = ws.cell(row=row_idx, column=col_total)
    if total_cell.value and isinstance(total_cell.value, str) and total_cell.value.startswith('=SUM('):
        print('Found total formula at row', row_idx)
        break
    print(f'Row {row_idx} - Unit value: {unit_cell.value!r} ({type(unit_cell.value).__name__}), num_format: {unit_cell.number_format}, Total value: {total_cell.value!r} ({type(total_cell.value).__name__}), num_format: {total_cell.number_format}')

print('Done')
