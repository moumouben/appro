import os, sys
from pathlib import Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.print_service import PrintService
from PyQt6.QtWidgets import QApplication


def run():
    app = QApplication(sys.argv)
    ps = PrintService(None)
    headers = ['ID', 'Name', 'Value']
    data = [
        [1, 'Item A', '10.00 DZD'],
        [2, 'Item B', '20.00 DZD']
    ]

    tmpdir = os.getcwd() + '\\tmp_test_exports'
    os.makedirs(tmpdir, exist_ok=True)
    filename = os.path.join(tmpdir, 'test_export_pdf.pdf')
    if os.path.exists(filename):
        os.remove(filename)

    ok = ps.export_to_pdf('Test PDF', headers, data, filename=filename, show_dialog=False)
    assert ok, 'PDF export returned False'
    assert os.path.exists(filename), 'PDF file not created'

    print('EXPORT PDF TEST: PASS')


if __name__ == '__main__':
    try:
        run()
        sys.exit(0)
    except AssertionError as e:
        print('EXPORT PDF TEST: FAIL -', e)
        sys.exit(1)
    except Exception as ex:
        print('EXPORT PDF TEST: ERROR -', ex)
        sys.exit(2)
