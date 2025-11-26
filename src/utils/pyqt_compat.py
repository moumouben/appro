"""
A small compatibility shim to import PyQt6 APIs (preferred) or fallback to PyQt5 if necessary.
This should be imported as early as possible by `main.py`.

This approach maps many PyQt5 symbols to a fake `PyQt6` namespace so existing `from PyQt6.* import ...` calls work.
It is a pragmatic compatibility layer — not a perfect API match for every possible Qt6 feature.
"""

import importlib
import sys
import types


def ensure_pyqt():
    # Detect availability of PyQt6 and PyQt5; we won't early-return because
    # we want to attempt aliasing even when PyQt6 is present (to ease migration).
    pyqt6_avail = False
    pyqt5_avail = False
    try:
        import PyQt6  # type: ignore
        pyqt6_avail = True
    except Exception:
        pyqt6_avail = False
    try:
        import PyQt5  # type: ignore
        pyqt5_avail = True
    except Exception:
        pyqt5_avail = False
    if not pyqt6_avail and not pyqt5_avail:
        # No Qt runtime available; nothing to do
        return

    # Build fake PyQt6 modules pointing to PyQt5 equivalents ONLY if PyQt6 isn't installed.
    # List of submodules we care about
    submodules = ['QtWidgets', 'QtCore', 'QtGui', 'QtPrintSupport']
    if not pyqt6_avail and pyqt5_avail:
        # Create a fake package module for PyQt6 so 'import PyQt6.QtWidgets' works
        pyqt6_pkg = types.ModuleType('PyQt6')
        # Mark it as a package so import mechanics allow submodules
        pyqt6_pkg.__path__ = []
        try:
            import importlib.util
            pyqt6_pkg.__spec__ = importlib.util.spec_from_loader('PyQt6', loader=None, is_package=True)
        except Exception:
            # Best-effort; this is non-fatal
            pass
        sys.modules['PyQt6'] = pyqt6_pkg

    for sub in submodules:
        try:
            mod5 = importlib.import_module('PyQt5.' + sub)
            fake_mod = types.ModuleType('PyQt6.' + sub)
            for attr in dir(mod5):
                try:
                    setattr(fake_mod, attr, getattr(mod5, attr))
                except Exception:
                    pass
            # Some enums/constants differ in PyQt6; ensure they map
            # Map Qt.AlignmentFlag.* -> Qt.Align* if not present
            if sub == 'QtCore':
                try:
                    # Map AlignCenter/Right/VCenter constants
                    if not hasattr(fake_mod, 'AlignmentFlag') and hasattr(mod5, 'Qt'):
                        setattr(fake_mod, 'AlignmentFlag', mod5.Qt)
                except Exception:
                    pass

            # Register the fake module in sys.modules to allow 'from PyQt6.QtWidgets import ...'
            if not pyqt6_avail:
                # Register the fake module in sys.modules to allow 'from PyQt6.QtWidgets import ...'
                sys.modules['PyQt6.' + sub] = fake_mod
        except Exception:
            # If a submodule is missing, skip it
            continue

    # Create some alias constants on the runtime Qt to improve compatibility
    try:
        # Import the runtime Qt constant object (PyQt6 if available else PyQt5)
        Qt = None
        try:
            # Prefer PyQt6.QtCore if present in sys.modules
            import importlib
            Qt_mod = importlib.import_module('PyQt6.QtCore') if 'PyQt6.QtCore' in sys.modules else importlib.import_module('PyQt5.QtCore')
            Qt = getattr(Qt_mod, 'Qt', None)
        except Exception:
            Qt = None

        if Qt is not None:
            # PointingHandCursor (PyQt5: Qt.PointingHandCursor, PyQt6: Qt.CursorShape.PointingHandCursor)
            if not hasattr(Qt, 'PointingHandCursor'):
                try:
                    if hasattr(Qt, 'CursorShape') and hasattr(Qt.CursorShape, 'PointingHandCursor'):
                        setattr(Qt, 'PointingHandCursor', Qt.CursorShape.PointingHandCursor)
                except Exception:
                    pass

            # KeepAspectRatio (PyQt5: Qt.KeepAspectRatio, PyQt6: Qt.AspectRatioMode.KeepAspectRatio)
            if not hasattr(Qt, 'KeepAspectRatio'):
                try:
                    if hasattr(Qt, 'AspectRatioMode') and hasattr(Qt.AspectRatioMode, 'KeepAspectRatio'):
                        setattr(Qt, 'KeepAspectRatio', Qt.AspectRatioMode.KeepAspectRatio)
                except Exception:
                    pass

            # SmoothTransformation (PyQt5: Qt.SmoothTransformation, PyQt6: Qt.TransformationMode.SmoothTransformation)
            if not hasattr(Qt, 'SmoothTransformation'):
                try:
                    if hasattr(Qt, 'TransformationMode') and hasattr(Qt.TransformationMode, 'SmoothTransformation'):
                        setattr(Qt, 'SmoothTransformation', Qt.TransformationMode.SmoothTransformation)
                except Exception:
                    pass

            # RichText (PyQt5: Qt.RichText, PyQt6: Qt.TextFormat.RichText)
            if not hasattr(Qt, 'RichText'):
                try:
                    if hasattr(Qt, 'TextFormat') and hasattr(Qt.TextFormat, 'RichText'):
                        setattr(Qt, 'RichText', Qt.TextFormat.RichText)
                except Exception:
                    pass
    except Exception:
        # Non-fatal — shims best-effort
        pass

    # Create a small proxy to augment Qt attributes (both PyQt6 and PyQt5)
    try:
        import importlib
        # Import QtCore either from PyQt6 or PyQt5, whichever is available.
        qt_mod_name = None
        try:
            import PyQt6  # type: ignore
            qt_mod_name = 'PyQt6.QtCore'
        except Exception:
            try:
                import PyQt5  # type: ignore
                qt_mod_name = 'PyQt5.QtCore'
            except Exception:
                qt_mod_name = None

        if qt_mod_name:
            qt_mod = importlib.import_module(qt_mod_name)
            real_Qt = getattr(qt_mod, 'Qt', None)
            # Ensure some top-level aliases exist directly on the real Qt object
            try:
                alias_map = {
                    'PointingHandCursor': ('CursorShape', 'PointingHandCursor'),
                    'KeepAspectRatio': ('AspectRatioMode', 'KeepAspectRatio'),
                    'SmoothTransformation': ('TransformationMode', 'SmoothTransformation'),
                    'RichText': ('TextFormat', 'RichText'),
                    'AlignCenter': ('AlignmentFlag', 'AlignCenter'),
                    'AlignRight': ('AlignmentFlag', 'AlignRight'),
                    'AlignVCenter': ('AlignmentFlag', 'AlignVCenter'),
                }
                if real_Qt is not None:
                    for alias, (enum_name, member_name) in alias_map.items():
                        try:
                            if not hasattr(real_Qt, alias) and hasattr(real_Qt, enum_name) and hasattr(getattr(real_Qt, enum_name), member_name):
                                setattr(real_Qt, alias, getattr(getattr(real_Qt, enum_name), member_name))
                        except Exception:
                            pass
            except Exception:
                pass
            if real_Qt is not None:
                class QtProxy:
                    def __getattr__(self, name):
                        # Return existing attribute if available
                        if hasattr(real_Qt, name):
                            return getattr(real_Qt, name)

                        # Alias mappings
                        try:
                            if name == 'PointingHandCursor':
                                # PyQt6: CursorShape.PointingHandCursor
                                if hasattr(real_Qt, 'CursorShape') and hasattr(real_Qt.CursorShape, 'PointingHandCursor'):
                                    return real_Qt.CursorShape.PointingHandCursor
                                # PyQt5: Qt.PointingHandCursor
                                if hasattr(real_Qt, 'PointingHandCursor'):
                                    return real_Qt.PointingHandCursor
                            if name == 'KeepAspectRatio':
                                if hasattr(real_Qt, 'AspectRatioMode') and hasattr(real_Qt.AspectRatioMode, 'KeepAspectRatio'):
                                    return real_Qt.AspectRatioMode.KeepAspectRatio
                                if hasattr(real_Qt, 'KeepAspectRatio'):
                                    return real_Qt.KeepAspectRatio
                            if name == 'SmoothTransformation':
                                if hasattr(real_Qt, 'TransformationMode') and hasattr(real_Qt.TransformationMode, 'SmoothTransformation'):
                                    return real_Qt.TransformationMode.SmoothTransformation
                                if hasattr(real_Qt, 'SmoothTransformation'):
                                    return real_Qt.SmoothTransformation
                            if name == 'RichText':
                                if hasattr(real_Qt, 'TextFormat') and hasattr(real_Qt.TextFormat, 'RichText'):
                                    return real_Qt.TextFormat.RichText
                                if hasattr(real_Qt, 'RichText'):
                                    return real_Qt.RichText
                        except Exception:
                            pass

                        raise AttributeError(name)

                # Replace the Qt symbol on the module with a proxy instance so attribute access works
                try:
                    # Update both PyQt5.QtCore and our fake PyQt6.QtCore (if exists)
                    proxy = QtProxy()
                    try:
                        qt_mod.Qt = proxy
                    except Exception:
                        pass
                    # If we created a fake PyQt6.QtCore module earlier, update its Qt as well
                    if (not pyqt6_avail) and 'PyQt6.QtCore' in sys.modules:
                        try:
                            sys.modules['PyQt6.QtCore'].Qt = proxy
                        except Exception:
                            pass
                except Exception:
                    # Last resort: attach the attributes directly on real_Qt if possible
                    try:
                        # Map a set of known alias attributes from nested enums to top-level Qt for PyQt5
                        alias_map = {
                            'PointingHandCursor': ('CursorShape', 'PointingHandCursor'),
                            'KeepAspectRatio': ('AspectRatioMode', 'KeepAspectRatio'),
                            'SmoothTransformation': ('TransformationMode', 'SmoothTransformation'),
                            'RichText': ('TextFormat', 'RichText'),
                            # Alignment flags
                            'AlignCenter': ('AlignmentFlag', 'AlignCenter'),
                            'AlignRight': ('AlignmentFlag', 'AlignRight'),
                            'AlignVCenter': ('AlignmentFlag', 'AlignVCenter'),
                        }
                        for alias, (enum_name, member_name) in alias_map.items():
                            try:
                                if not hasattr(real_Qt, alias) and hasattr(real_Qt, enum_name) and hasattr(getattr(real_Qt, enum_name), member_name):
                                    setattr(real_Qt, alias, getattr(getattr(real_Qt, enum_name), member_name))
                            except Exception:
                                pass
                    except Exception:
                        pass
    except Exception:
        pass


__all__ = ['ensure_pyqt']
