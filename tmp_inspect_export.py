import os, glob, openpyxl
folder = os.path.join(os.getcwd(), 'tmp_test_exports')
print('tmp dir:', folder)
files = glob.glob(os.path.join(folder, 'Articles_*.xlsx'))
if not files:
    print('No files found')
else:
    file = max(files, key=os.path.getmtime)
    print('file:', file)
    wb = openpyxl.load_workbook(file, data_only=False)
    ws = wb.active
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
    print('headers:', headers)
    col_unit = headers.index('Unit Price') + 1
    col_total = headers.index('Price Total') + 1
    for row_idx in range(2, ws.max_row+1):
        unit = ws.cell(row=row_idx, column=col_unit).value
        unit_fmt = ws.cell(row=row_idx, column=col_unit).number_format
        total = ws.cell(row=row_idx, column=col_total).value
        total_fmt = ws.cell(row=row_idx, column=col_total).number_format
        print('row', row_idx, 'unit:', unit, type(unit), 'fmt:', unit_fmt, 'total:', total, type(total), 'fmt:', total_fmt)
