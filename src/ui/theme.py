MODERN_COLORS = {
    'primary': '#3B82F6',        # Blue 500 - أزرق!
    'primary_light': '#60A5FA',  # Blue 400
    'primary_dark': '#2563EB',   # Blue 600
    'primary_darker': '#1D4ED8', # Blue 700
    
    'secondary': '#0EA5E9',      # Sky 500 - سماوي!
    'secondary_light': '#38BDF8',# Sky 400
    'secondary_dark': '#0284C7', # Sky 600
    
    'accent': '#F59E0B',         # Amber 500
    'accent_light': '#FCD34D',   # Amber 300
    'accent_dark': '#D97706',    # Amber 600
    
    'danger': '#EF4444',         # Red 500
    'danger_light': '#FCA5A5',   # Red 300
    'danger_dark': '#DC2626',    # Red 600
    
    'success': '#10B981',        # Emerald 500
    'success_light': '#6EE7B7',  # Emerald 300
    'success_dark': '#059669',   # Emerald 600
    
    'info': '#3B82F6',           # Blue 500
    'info_light': '#93C5FD',     # Blue 300
    'info_dark': '#2563EB',      # Blue 600
    
    'bg': '#F9FAFB',             # Gray 50
    'bg_light': '#FFFFFF',       # White
    'bg_secondary': '#F3F4F6',   # Gray 100
    
    'fg': '#111827',             # Gray 900
    'fg_light': '#6B7280',       # Gray 500
    'fg_lighter': '#9CA3AF',     # Gray 400
    
    'border': '#E5E7EB',         # Gray 200
    'border_light': '#F3F4F6',   # Gray 100
    'border_dark': '#D1D5DB',    # Gray 300
    
    'sidebar_bg': '#F3F4F6',     # Gray 100 - خلفية فاتحة
    'sidebar_fg': '#111827',     # Gray 900 - نص أسود
    'sidebar_hover': '#E5E7EB',  # Gray 200
    
    'gradient_start': '#3B82F6', # Blue 500
    'gradient_end': '#0EA5E9',   # Sky 500
    
    'shadow': 'rgba(59, 130, 246, 0.2)',
    'shadow_lg': 'rgba(59, 130, 246, 0.3)',
}

def get_button_style(color_key='primary', colors=MODERN_COLORS, size='medium'):
    color = colors.get(color_key, colors['primary'])
    color_light = colors.get(f'{color_key.split("_")[0]}_light', color)
    color_dark = colors.get(f'{color_key.split("_")[0]}_dark', color)
    
    if size == 'small':
        padding = '6px 16px'
        font_size = '12px'
    elif size == 'large':
        padding = '14px 28px'
        font_size = '15px'
    else:
        padding = '10px 24px'
        font_size = '13px'
    
    return f"""
        QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 {color}, stop:1 {color_dark});
            color: white;
            border: none;
            border-radius: 10px;
            padding: {padding};
            font-weight: 600;
            font-size: {font_size};
            font-family: 'Segoe UI', sans-serif;
            letter-spacing: 0.5px;
        }}
        QPushButton:hover {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 {color_light}, stop:1 {color});
            margin-top: -1px;
            padding-bottom: {int(padding.split('px')[0].split()[-1]) + 1}px;
        }}
        QPushButton:pressed {{
            background: {color_dark};
            margin-top: 1px;
            padding-top: {int(padding.split('px')[0].split()[-1]) + 1}px;
        }}
        QPushButton:disabled {{
            background: {colors['border']};
            color: {colors['fg_lighter']};
        }}
    """

def get_input_style(colors=MODERN_COLORS):
    return f"""
        QLineEdit {{
            background-color: {colors['bg_light']};
            color: {colors['fg']};
            border: 2px solid {colors['border']};
            border-radius: 10px;
            padding: 12px 16px;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
            selection-background-color: {colors['primary_light']};
        }}
        QLineEdit:focus {{
            border: 2px solid {colors['primary']};
            background-color: #F8FAFC;
        }}
        QLineEdit:hover {{
            border: 2px solid {colors['primary_light']};
        }}
        QComboBox {{
            background-color: {colors['bg_light']};
            color: {colors['fg']};
            border: 2px solid {colors['border']};
            border-radius: 10px;
            padding: 10px 16px;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
        }}
        QComboBox:focus {{
            border: 2px solid {colors['primary']};
        }}
        QComboBox:hover {{
            border: 2px solid {colors['primary_light']};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        QComboBox::down-arrow {{
            image: url(:/icons/down-arrow.png);
            width: 12px;
            height: 12px;
        }}
        QSpinBox, QDoubleSpinBox {{
            background-color: {colors['bg_light']};
            color: {colors['fg']};
            border: 2px solid {colors['border']};
            border-radius: 10px;
            padding: 10px 16px;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
        }}
        QSpinBox:focus, QDoubleSpinBox:focus {{
            border: 2px solid {colors['primary']};
        }}
        QSpinBox::up-button, QDoubleSpinBox::up-button,
        QSpinBox::down-button, QDoubleSpinBox::down-button {{
            border: none;
            background: transparent;
            width: 20px;
        }}
    """

def get_label_style(colors=MODERN_COLORS, size='normal'):
    if size == 'title':
        font_size = '24px'
        font_weight = '700'
        color = colors['primary']
    elif size == 'subtitle':
        font_size = '16px'
        font_weight = '600'
        color = colors['fg_light']
    else:
        font_size = '13px'
        font_weight = '400'
        color = colors['fg']
    
    return f"""
        QLabel {{
            color: {color};
            font-family: 'Segoe UI', sans-serif;
            font-size: {font_size};
            font-weight: {font_weight};
        }}
    """

def get_table_style(colors=MODERN_COLORS):
    return f"""
        QTableWidget {{
            background-color: {colors['bg_light']};
            gridline-color: transparent;
            border: none;
            border-radius: 12px;
            selection-background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {colors['primary']}, stop:1 {colors['secondary']});
            selection-color: white;
            font-size: 13px;
            font-family: 'Segoe UI', sans-serif;
            outline: none;
            alternate-background-color: #F8FAFC;
        }}
        QTableWidget::item {{
            padding: 14px 18px;
            border: none;
            border-bottom: 1px solid {colors['border_light']};
        }}
        QTableWidget::item:hover {{
            background-color: #DBEAFE;
            color: {colors['primary_darker']};
            font-weight: 500;
        }}
        QTableWidget::item:selected {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {colors['primary']}, stop:1 {colors['secondary']});
            color: white;
            font-weight: 600;
        }}
        QTableWidget::item:selected:hover {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {colors['primary_dark']}, stop:1 {colors['secondary_dark']});
        }}
        QHeaderView::section {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {colors['primary']}, stop:1 {colors['primary_dark']});
            color: white;
            padding: 14px 18px;
            border: none;
            border-right: 1px solid rgba(255, 255, 255, 0.1);
            font-weight: 700;
            font-size: 13px;
            font-family: 'Segoe UI', sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        QHeaderView::section:first {{
            border-top-left-radius: 10px;
        }}
        QHeaderView::section:last {{
            border-top-right-radius: 10px;
            border-right: none;
        }}
        QHeaderView::section:hover {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {colors['primary_light']}, stop:1 {colors['primary']});
            /* cursor property removed for PyQt compatibility */
        }}
        QHeaderView::section:pressed {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {colors['primary_dark']}, stop:1 {colors['primary_darker']});
        }}
        QTableWidget QTableCornerButton::section {{
            background: {colors['primary']};
            border: none;
            border-top-left-radius: 10px;
        }}
        QTableWidget::scrollArea {{
            border: none;
        }}
    """

def get_dialog_style(colors=MODERN_COLORS):
    return f"""
        QDialog {{
            background-color: {colors['bg']};
            color: {colors['fg']};
            font-family: 'Segoe UI', sans-serif;
        }}
    """

def get_frame_style(colors=MODERN_COLORS, style_type='default'):
    if style_type == 'card':
        return f"""
            QFrame {{
                background-color: {colors['bg_light']};
                border: 1px solid {colors['border']};
                border-radius: 16px;
                padding: 24px;
            }}
        """
    elif style_type == 'elevated':
        return f"""
            QFrame {{
                background-color: {colors['bg_light']};
                border: none;
                border-radius: 16px;
                padding: 24px;
            }}
        """
    else:
        return f"""
            QFrame {{
                background-color: {colors['bg_light']};
                border: none;
                border-radius: 12px;
            }}
        """

def get_main_window_style(colors=MODERN_COLORS):
    return f"""
        QMainWindow {{
            background-color: {colors['bg']};
            color: {colors['fg']};
            font-family: 'Segoe UI', sans-serif;
        }}
        QWidget {{
            background-color: {colors['bg']};
            color: {colors['fg']};
            font-family: 'Segoe UI', sans-serif;
        }}
    """

def get_menu_style(colors=MODERN_COLORS):
    return f"""
        QMenuBar {{
            background-color: {colors['bg_light']};
            color: {colors['fg']};
            border-bottom: 1px solid {colors['border']};
            font-family: 'Segoe UI', sans-serif;
            font-size: 13px;
            padding: 4px;
        }}
        QMenuBar::item {{
            padding: 6px 12px;
            border-radius: 6px;
            margin-right: 4px;
        }}
        QMenuBar::item:selected {{
            background-color: {colors['bg_secondary']};
            color: {colors['primary']};
        }}
        QMenu {{
            background-color: {colors['bg_light']};
            color: {colors['fg']};
            border: 1px solid {colors['border']};
            border-radius: 12px;
            padding: 6px;
            font-family: 'Segoe UI', sans-serif;
            font-size: 13px;
        }}
        QMenu::item {{
            padding: 8px 24px 8px 12px;
            border-radius: 6px;
            margin: 2px 0;
        }}
        QMenu::item:selected {{
            background-color: {colors['primary_light']};
            color: white;
        }}
        QMenu::separator {{
            height: 1px;
            background: {colors['border']};
            margin: 6px 0;
        }}
    """

def get_sidebar_style(colors=MODERN_COLORS):
    return f"""
        QFrame {{
            background-color: {colors['sidebar_bg']};
            border: none;
        }}
        QPushButton {{
            background-color: transparent;
            color: {colors['sidebar_fg']};
            border: none;
            border-radius: 10px;
            padding: 12px 16px;
            text-align: left;
            font-family: 'Segoe UI', sans-serif;
            font-size: 13px;
            font-weight: 500;
            margin: 4px 12px;
        }}
        QPushButton:hover {{
            background-color: {colors['sidebar_hover']};
            color: white;
        }}
        QPushButton:pressed {{
            background-color: {colors['primary']};
            color: white;
        }}
    """

def get_scrollbar_style(colors=MODERN_COLORS):
    return f"""
        QScrollBar:vertical {{
            border: none;
            background-color: transparent;
            width: 10px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background-color: {colors['border_dark']};
            border-radius: 5px;
            min-height: 30px;
            margin: 2px;
        }}
        QScrollBar::handle:vertical:hover {{
            background-color: {colors['fg_lighter']};
        }}
        QScrollBar:horizontal {{
            border: none;
            background-color: transparent;
            height: 10px;
            margin: 0;
        }}
        QScrollBar::handle:horizontal {{
            background-color: {colors['border_dark']};
            border-radius: 5px;
            min-width: 30px;
            margin: 2px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background-color: {colors['fg_lighter']};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            border: none;
            background: none;
        }}
    """
