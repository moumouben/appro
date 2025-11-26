from PyQt6.QtGui import QColor, QLinearGradient, QPalette
from PyQt6.QtCore import Qt

# ألوان عصرية مذهلة
STUNNING_COLORS = {
    # ألوان رئيسية - تدرج أزرق وبنفسجي
    'primary': '#667eea',
    'primary_dark': '#5568d3',
    'primary_light': '#7c8ff0',
    'primary_glow': 'rgba(102, 126, 234, 0.3)',
    
    # ألوان ثانوية - تدرج وردي
    'secondary': '#f093fb',
    'secondary_dark': '#d67ee8',
    'secondary_light': '#f5acfc',
    
    # ألوان مميزة
    'accent': '#4facfe',
    'accent_dark': '#3a8fd6',
    'accent_glow': 'rgba(79, 172, 254, 0.3)',
    
    # ألوان الحالة
    'success': '#00d4aa',
    'success_glow': 'rgba(0, 212, 170, 0.3)',
    'warning': '#ffd93d',
    'warning_glow': 'rgba(255, 217, 61, 0.3)',
    'danger': '#ff6b6b',
    'danger_glow': 'rgba(255, 107, 107, 0.3)',
    'info': '#4fc3f7',
    
    # خلفيات
    'bg': '#f8f9fe',
    'bg_dark': '#e8ecf7',
    'bg_card': '#ffffff',
    'bg_hover': '#f0f3fa',
    
    # خلفية الشريط الجانبي - تدرج غامق
    'sidebar_bg': '#1e293b',
    'sidebar_bg_light': '#2d3b52',
    'sidebar_hover': '#334155',
    'sidebar_active': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #667eea, stop:1 #764ba2)',
    
    # النصوص
    'text': '#1e293b',
    'text_light': '#64748b',
    'text_lighter': '#94a3b8',
    'text_white': '#ffffff',
    
    # حدود
    'border': '#e2e8f0',
    'border_light': '#f1f5f9',
    'border_focus': '#667eea',
    
    # ظلال
    'shadow': 'rgba(100, 116, 139, 0.12)',
    'shadow_lg': 'rgba(100, 116, 139, 0.2)',
    'shadow_glow': 'rgba(102, 126, 234, 0.4)',
    
    # تدرجات خاصة
    'gradient_primary': 'qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #667eea, stop:1 #764ba2)',
    'gradient_secondary': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f093fb, stop:1 #f5576c)',
    'gradient_success': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4aa, stop:1 #00b894)',
    'gradient_info': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4facfe, stop:1 #00f2fe)',
    'gradient_header': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #667eea, stop:0.5 #764ba2, stop:1 #f093fb)',
}

def get_stunning_stylesheet():
    return f"""
    /* ==================== GLOBAL ==================== */
    * {{
        font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    
    QWidget {{
        background-color: transparent;
        color: {STUNNING_COLORS['text']};
    }}
    
    /* ==================== MAIN WINDOW ==================== */
    QMainWindow {{
        background: {STUNNING_COLORS['bg']};
    }}
    
    /* ==================== BUTTONS ==================== */
    QPushButton {{
        background: {STUNNING_COLORS['gradient_primary']};
        color: white;
        border: none;
        border-radius: 12px;
        padding: 14px 28px;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 0.5px;
        min-height: 45px;
    }}
    
    QPushButton:hover {{
        background: {STUNNING_COLORS['gradient_primary']};
        box-shadow: 0 8px 20px {STUNNING_COLORS['primary_glow']};
    }}
    
    QPushButton:pressed {{
        background: {STUNNING_COLORS['primary_dark']};
    }}
    
    QPushButton:disabled {{
        background: {STUNNING_COLORS['bg_dark']};
        color: {STUNNING_COLORS['text_lighter']};
    }}
    
    /* أزرار ملونة */
    QPushButton#addBtn {{
        background: {STUNNING_COLORS['gradient_success']};
    }}
    
    QPushButton#addBtn:hover {{
        box-shadow: 0 8px 20px {STUNNING_COLORS['success_glow']};
    }}
    
    QPushButton#deleteBtn {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
            stop:0 {STUNNING_COLORS['danger']}, stop:1 #ee5a6f);
    }}
    
    QPushButton#deleteBtn:hover {{
        box-shadow: 0 8px 20px {STUNNING_COLORS['danger_glow']};
    }}
    
    QPushButton#editBtn {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
            stop:0 {STUNNING_COLORS['warning']}, stop:1 #ffc837);
    }}
    
    QPushButton#editBtn:hover {{
        box-shadow: 0 8px 20px {STUNNING_COLORS['warning_glow']};
    }}
    
    QPushButton#refreshBtn {{
        background: {STUNNING_COLORS['gradient_info']};
    }}
    
    QPushButton#refreshBtn:hover {{
        box-shadow: 0 8px 20px {STUNNING_COLORS['accent_glow']};
    }}
    
    /* ==================== SIDEBAR BUTTONS ==================== */
    QPushButton#sidebarBtn {{
        background-color: transparent;
        color: {STUNNING_COLORS['text_white']};
        border: none;
        border-radius: 12px;
        padding: 14px 18px;
        text-align: left;
        font-size: 13px;
        font-weight: 500;
        margin: 2px 0;
        border-left: 3px solid transparent;
    }}
    
    QPushButton#sidebarBtn:hover {{
        background-color: {STUNNING_COLORS['sidebar_hover']};
        border-left-color: {STUNNING_COLORS['primary']};
        padding-left: 15px;
    }}
    
    QPushButton#sidebarBtn:checked {{
        background: {STUNNING_COLORS['sidebar_active']};
        color: white;
        font-weight: 700;
        border-left-color: {STUNNING_COLORS['accent']};
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.5);
    }}
    
    /* ==================== INPUT FIELDS ==================== */
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit, QTextEdit {{
        background-color: {STUNNING_COLORS['bg_card']};
        border: 2px solid {STUNNING_COLORS['border']};
        border-radius: 10px;
        padding: 12px 16px;
        font-size: 13px;
        color: {STUNNING_COLORS['text']};
        selection-background-color: {STUNNING_COLORS['primary']};
    }}
    
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, 
    QComboBox:focus, QDateEdit:focus, QTextEdit:focus {{
        border: 2px solid {STUNNING_COLORS['primary']};
        background-color: white;
        box-shadow: 0 0 0 4px {STUNNING_COLORS['primary_glow']};
    }}
    
    QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, 
    QComboBox:hover, QDateEdit:hover {{
        border-color: {STUNNING_COLORS['primary_light']};
        background-color: white;
    }}
    
    /* ==================== COMBO BOX ==================== */
    QComboBox::drop-down {{
        border: none;
        width: 35px;
        padding-right: 10px;
    }}
    
    QComboBox::down-arrow {{
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 7px solid {STUNNING_COLORS['primary']};
    }}
    
    QComboBox QAbstractItemView {{
        background-color: white;
        border: 2px solid {STUNNING_COLORS['border']};
        border-radius: 12px;
        selection-background-color: {STUNNING_COLORS['primary']};
        selection-color: white;
        padding: 8px;
        outline: none;
    }}
    
    QComboBox QAbstractItemView::item {{
        min-height: 40px;
        border-radius: 8px;
        padding-left: 10px;
    }}
    
    QComboBox QAbstractItemView::item:hover {{
        background-color: {STUNNING_COLORS['bg_hover']};
    }}
    
    /* ==================== TABLE ==================== */
    QTableWidget {{
        background-color: white;
        border: none;
        border-radius: 16px;
        gridline-color: {STUNNING_COLORS['border_light']};
        selection-background-color: {STUNNING_COLORS['primary']};
        selection-color: white;
    }}
    
    QTableWidget::item {{
        padding: 12px 8px;
        border-bottom: 1px solid {STUNNING_COLORS['border_light']};
    }}
    
    QTableWidget::item:selected {{
        background: {STUNNING_COLORS['gradient_primary']};
        color: white;
        border-radius: 6px;
    }}
    
    QTableWidget::item:hover {{
        background-color: {STUNNING_COLORS['bg_hover']};
    }}
    
    QHeaderView::section {{
        background: {STUNNING_COLORS['gradient_header']};
        color: white;
        padding: 14px 8px;
        border: none;
        font-weight: 700;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    
    QHeaderView::section:first {{
        border-top-left-radius: 16px;
    }}
    
    QHeaderView::section:last {{
        border-top-right-radius: 16px;
    }}
    
    /* ==================== SCROLLBAR ==================== */
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        border-radius: 5px;
        margin: 0px;
    }}
    
    QScrollBar::handle:vertical {{
        background: {STUNNING_COLORS['gradient_primary']};
        border-radius: 5px;
        min-height: 30px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background: {STUNNING_COLORS['primary_dark']};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QScrollBar:horizontal {{
        background: transparent;
        height: 10px;
        border-radius: 5px;
    }}
    
    QScrollBar::handle:horizontal {{
        background: {STUNNING_COLORS['gradient_primary']};
        border-radius: 5px;
        min-width: 30px;
    }}
    
    /* ==================== TAB WIDGET ==================== */
    QTabWidget::pane {{
        border: none;
        background-color: white;
        border-radius: 16px;
        padding: 15px;
    }}
    
    QTabBar::tab {{
        background: transparent;
        color: {STUNNING_COLORS['text_light']};
        padding: 12px 24px;
        margin-right: 6px;
        border: none;
        border-radius: 10px 10px 0 0;
        font-weight: 600;
    }}
    
    QTabBar::tab:selected {{
        background: {STUNNING_COLORS['gradient_primary']};
        color: white;
    }}
    
    QTabBar::tab:hover:!selected {{
        background-color: {STUNNING_COLORS['bg_hover']};
        color: {STUNNING_COLORS['primary']};
    }}
    
    /* ==================== LABELS ==================== */
    QLabel {{
        color: {STUNNING_COLORS['text']};
        background: transparent;
    }}
    
    QLabel#titleLabel {{
        font-size: 32px;
        font-weight: 800;
        color: white;
        letter-spacing: 1px;
    }}
    
    QLabel#subtitleLabel {{
        font-size: 14px;
        color: rgba(255, 255, 255, 0.95);
    }}
    
    QLabel#cardTitle {{
        font-size: 20px;
        font-weight: 700;
        color: {STUNNING_COLORS['text']};
        padding: 12px;
    }}
    
    QLabel#sectionTitle {{
        font-size: 11px;
        font-weight: 700;
        color: {STUNNING_COLORS['text_lighter']};
        text-transform: uppercase;
        letter-spacing: 1.5px;
        padding: 10px 8px 5px 8px;
    }}
    
    /* ==================== FRAMES ==================== */
    QFrame#card {{
        background-color: white;
        border-radius: 18px;
        border: 1px solid {STUNNING_COLORS['border']};
        padding: 20px;
    }}
    
    QFrame#headerFrame {{
        background: {STUNNING_COLORS['gradient_header']};
        border: none;
        min-height: 120px;
        border-bottom: 4px solid {STUNNING_COLORS['primary']};
    }}
    
    QFrame#sidebar {{
        background: {STUNNING_COLORS['sidebar_bg']};
        border-right: 3px solid {STUNNING_COLORS['primary']};
    }}
    
    /* ==================== GROUP BOX ==================== */
    QGroupBox {{
        background-color: white;
        border: 2px solid {STUNNING_COLORS['border']};
        border-radius: 14px;
        margin-top: 18px;
        padding-top: 18px;
        font-weight: 700;
        font-size: 14px;
        color: {STUNNING_COLORS['text']};
    }}
    
    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 6px 18px;
        background: {STUNNING_COLORS['gradient_primary']};
        color: white;
        border-radius: 10px;
        margin-left: 12px;
        font-weight: 700;
    }}
    
    /* ==================== STATUS BAR ==================== */
    QStatusBar {{
        background: white;
        color: {STUNNING_COLORS['text']};
        border-top: 3px solid {STUNNING_COLORS['primary']};
        padding: 8px;
        font-size: 11px;
    }}
    
    /* ==================== MENU BAR ==================== */
    QMenuBar {{
        background: {STUNNING_COLORS['gradient_header']};
        color: white;
        padding: 6px;
        border-bottom: 3px solid {STUNNING_COLORS['primary']};
    }}
    
    QMenuBar::item {{
        background: transparent;
        padding: 10px 18px;
        border-radius: 8px;
        margin: 2px 4px;
        font-weight: 600;
    }}
    
    QMenuBar::item:selected {{
        background-color: rgba(255, 255, 255, 0.25);
    }}
    
    QMenu {{
        background-color: white;
        border: 2px solid {STUNNING_COLORS['border']};
        border-radius: 12px;
        padding: 8px;
    }}
    
    QMenu::item {{
        padding: 12px 35px 12px 18px;
        border-radius: 8px;
        margin: 3px;
        font-size: 13px;
    }}
    
    QMenu::item:selected {{
        background: {STUNNING_COLORS['gradient_primary']};
        color: white;
    }}
    
    /* ==================== PROGRESS BAR ==================== */
    QProgressBar {{
        background-color: {STUNNING_COLORS['bg_dark']};
        border: none;
        border-radius: 12px;
        text-align: center;
        color: white;
        font-weight: 700;
        height: 24px;
    }}
    
    QProgressBar::chunk {{
        background: {STUNNING_COLORS['gradient_success']};
        border-radius: 12px;
    }}
    
    /* ==================== CHECKBOX ==================== */
    QCheckBox {{
        spacing: 10px;
        color: {STUNNING_COLORS['text']};
    }}
    
    QCheckBox::indicator {{
        width: 22px;
        height: 22px;
        border-radius: 6px;
        border: 2px solid {STUNNING_COLORS['border']};
        background: white;
    }}
    
    QCheckBox::indicator:checked {{
        background: {STUNNING_COLORS['gradient_primary']};
        border-color: {STUNNING_COLORS['primary']};
        image: url(none);
    }}
    
    QCheckBox::indicator:hover {{
        border-color: {STUNNING_COLORS['primary']};
    }}
    
    /* ==================== RADIO BUTTON ==================== */
    QRadioButton {{
        spacing: 10px;
        color: {STUNNING_COLORS['text']};
    }}
    
    QRadioButton::indicator {{
        width: 22px;
        height: 22px;
        border-radius: 11px;
        border: 2px solid {STUNNING_COLORS['border']};
        background: white;
    }}
    
    QRadioButton::indicator:checked {{
        background: {STUNNING_COLORS['primary']};
        border-color: {STUNNING_COLORS['primary']};
    }}
    
    /* ==================== TOOL TIP ==================== */
    QToolTip {{
        background-color: {STUNNING_COLORS['sidebar_bg']};
        color: white;
        border: 2px solid {STUNNING_COLORS['primary']};
        border-radius: 10px;
        padding: 10px;
        font-size: 12px;
    }}
    
    /* ==================== DIALOG ==================== */
    QDialog {{
        background-color: {STUNNING_COLORS['bg']};
        border-radius: 16px;
    }}
    
    QMessageBox {{
        background-color: white;
    }}
    """

def get_card_style():
    """أسلوب البطاقات مع ظل جميل"""
    return f"""
        background-color: white;
        border-radius: 18px;
        border: 1px solid {STUNNING_COLORS['border']};
        padding: 24px;
    """

def get_gradient_button_style(gradient_type='primary'):
    """أزرار مع تدرجات مختلفة"""
    gradients = {
        'primary': STUNNING_COLORS['gradient_primary'],
        'success': STUNNING_COLORS['gradient_success'],
        'info': STUNNING_COLORS['gradient_info'],
        'secondary': STUNNING_COLORS['gradient_secondary'],
    }
    
    return f"""
        QPushButton {{
            background: {gradients.get(gradient_type, gradients['primary'])};
            color: white;
            border: none;
            border-radius: 12px;
            padding: 14px 28px;
            font-weight: 700;
            font-size: 14px;
        }}
        QPushButton:hover {{
            box-shadow: 0 10px 25px {STUNNING_COLORS['primary_glow']};
        }}
    """
