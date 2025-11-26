import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.utils.pyqt_compat import ensure_pyqt


def run():
    ensure_pyqt()
    import importlib
    runtime = None
    if importlib.util.find_spec('PyQt6'):
        import PyQt6
        from PyQt6.QtCore import Qt
        runtime = 'pyqt6'
    elif importlib.util.find_spec('PyQt5'):
        import PyQt5
        from PyQt5.QtCore import Qt
        runtime = 'pyqt5'
    else:
        raise SystemExit('No PyQt available')

    # Check that some common attributes exist on Qt
    attrs = ['PointingHandCursor', 'CursorShape', 'KeepAspectRatio', 'AspectRatioMode', 'SmoothTransformation', 'TransformationMode', 'RichText', 'TextFormat', 'AlignCenter', 'AlignRight', 'AlignVCenter']

    missing = []
    for a in attrs:
        try:
            getattr(Qt, a)
        except Exception:
            missing.append(a)

    assert not missing, f'Missing Qt attributes for {runtime}: {missing}'
    print('PYQT COMPAT TEST: PASS - runtime', runtime)


if __name__ == '__main__':
    try:
        run()
        sys.exit(0)
    except AssertionError as e:
        print('PYQT COMPAT TEST: FAIL -', e)
        sys.exit(1)
    except Exception as ex:
        print('PYQT COMPAT TEST: ERROR -', ex)
        sys.exit(2)
