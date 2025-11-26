import glob, os, openpyxl
files = glob.glob('tmp_test_exports/Articles_*.xlsx')
if not files:
    print('No export file found in tmp_test_exports')
    raise SystemExit(1)
file = max(files, key=os.path.getmtime)
print('File:', file)
wb = openpyxl.load_workbook(file)
ws = wb.active
headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
print('Headers:', headers)
for i,row in enumerate(ws.iter_rows(values_only=True), start=1):
    if i<=10 or i>len(list(ws.rows))-5:
        print(i, row)
    if i==6:
        col_unit = headers.index('Unit Price') + 1
        col_total = headers.index('Price Total') + 1
        cell_unit = ws.cell(row=i, column=col_unit)
        cell_total = ws.cell(row=i, column=col_total)
        print('Row 6 unit cell value:', cell_unit.value, 'type:', type(cell_unit.value), 'format:', cell_unit.number_format)
        print('Row 6 total cell value:', cell_total.value, 'type:', type(cell_total.value), 'format:', cell_total.number_format)
print('Done')
