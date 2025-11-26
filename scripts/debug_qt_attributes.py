from src.utils.pyqt_compat import ensure_pyqt
ensure_pyqt()

# Try to detect info for PyQt6 or PyQt5 runtime
try:
    import importlib
    if importlib.util.find_spec('PyQt6'):
        import PyQt6
        from PyQt6.QtCore import Qt
        print('PyQt6 runtime detected')
    elif importlib.util.find_spec('PyQt5'):
        import PyQt5
        from PyQt5.QtCore import Qt
        print('PyQt5 runtime detected')
    else:
        print('No PyQt runtime detected')
        raise SystemExit(1)

    # Print Qt doc
    print('Qt is type:', type(Qt))
    # Check attributes
    for attr in ['PointingHandCursor', 'CursorShape', 'KeepAspectRatio', 'AspectRatioMode', 'SmoothTransformation', 'TransformationMode', 'RichText', 'TextFormat']:
        try:
            val = getattr(Qt, attr)
            print('Has attr', attr, '->', val)
        except Exception as e:
            print('No attr', attr, '->', e)

except Exception as ex:
    print('Error:', ex)
