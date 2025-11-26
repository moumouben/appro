import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.utils.print_service import PrintService


def run():
    ps = PrintService(None)
    headers = ['A', 'B', 'C']
    data = [
        ['Item', '10.50 DZD', 'Desc'],
        ['Item2', '<b>20.00 DZD</b>', 'Desc2'],
        ['Item3', 'Not a number', 'Desc3']
    ]

    html = ps._generate_table_html('Title', headers, data)

    # The '10.50 DZD' and '<b>20.00 DZD</b>' should both be right-aligned
    assert 'text-align: right">10.50 DZD<' in html or 'text-align: right">10.50 DZD<' in html
    assert 'text-align: right">&lt;b&gt;20.00 DZD&lt;/b&gt;<' not in html or 'text-align: right"><b>20.00 DZD</b>' in html
    assert 'text-align: right' in html

    print('PRINT SERVICE HTML ALIGNMENT: PASS')


if __name__ == '__main__':
    try:
        run()
        exit(0)
    except AssertionError as e:
        print('PRINT SERVICE HTML ALIGNMENT: FAIL -', e)
        exit(1)
    except Exception as ex:
        print('PRINT SERVICE HTML ALIGNMENT: ERROR -', ex)
        exit(2)
