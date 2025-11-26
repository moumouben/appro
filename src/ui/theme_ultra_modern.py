from PyQt6.QtGui import QColor, QLinearGradient, QPalette
from PyQt6.QtCore import Qt

ULTRA_MODERN_COLORS = {
    'primary': '#6C63FF',
    'primary_dark': '#5750E6',
    'primary_light': '#8B85FF',
    'secondary': '#FF6584',
    'accent': '#00D9FF',
    'success': '#00E676',
    'warning': '#FFC107',
    'danger': '#FF5252',
    'bg': '#F8F9FA',
    'bg_dark': '#1A1A2E',
    'card': '#FFFFFF',
    'card_hover': '#F5F7FA',
    'text': '#2C3E50',
    'text_light': '#7F8C8D',
    'border': '#E0E7FF',
    'sidebar': '#16213E',
    'sidebar_hover': '#1F2C4A',
    'gradient_start': '#667EEA',
    'gradient_end': '#764BA2',
}

def get_ultra_modern_stylesheet():
    return f"""
    /* ============== MAIN WINDOW ============== */
    QMainWindow {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['bg']}, 
            stop:1 #E8EAF6);
    }}
    
    /* ============== WIDGETS ============== */
    QWidget {{
        background-color: transparent;
        color: {ULTRA_MODERN_COLORS['text']};
        font-family: 'Segoe UI', 'SF Pro Display', Arial, sans-serif;
        font-size: 13px;
    }}
    
    /* ============== BUTTONS ============== */
    QPushButton {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_dark']});
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 1px;
        min-height: 40px;
    }}
    
    QPushButton:hover {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['primary_light']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary']});
        /* transform removed for PyQt compatibility */
    }}
    
    QPushButton:pressed {{
        background: {ULTRA_MODERN_COLORS['primary_dark']};
        /* transform removed for PyQt compatibility */
    }}
    
    QPushButton#addBtn {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['success']}, 
            stop:1 #00C853);
    }}
    
    QPushButton#addBtn:hover {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 #69F0AE, 
            stop:1 {ULTRA_MODERN_COLORS['success']});
    }}
    
    QPushButton#deleteBtn {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['danger']}, 
            stop:1 #D32F2F);
    }}
    
    QPushButton#deleteBtn:hover {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 #FF8A80, 
            stop:1 {ULTRA_MODERN_COLORS['danger']});
    }}
    
    QPushButton#editBtn {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['warning']}, 
            stop:1 #FFA000);
    }}
    
    QPushButton#refreshBtn {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['accent']}, 
            stop:1 #00BCD4);
    }}
    
    /* ============== SIDEBAR BUTTONS ============== */
    QPushButton#sidebarBtn {{
        background-color: transparent;
        color: #ECEFF1;
        border: none;
        border-radius: 12px;
        padding: 15px 20px;
        text-align: left;
        font-size: 14px;
        font-weight: 500;
        margin: 3px 0;
    }}
    
    QPushButton#sidebarBtn:hover {{
        background-color: {ULTRA_MODERN_COLORS['sidebar_hover']};
        border-left: 4px solid {ULTRA_MODERN_COLORS['primary']};
        padding-left: 16px;
    
    QPushButton#sidebarBtn:checked {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.25);
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_light']});
        color: white;
        border-left: 4px solid {ULTRA_MODERN_COLORS['accent']};
    
        padding-left: 16px;
    }}
    
    /* ============== INPUT FIELDS ============== */
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit, QTextEdit {{
        background-color: {ULTRA_MODERN_COLORS['card']};
        border: 2px solid {ULTRA_MODERN_COLORS['border']};
        border-radius: 10px;
        padding: 12px 15px;
        font-size: 13px;
        color: {ULTRA_MODERN_COLORS['text']};
        selection-background-color: {ULTRA_MODERN_COLORS['primary']};
    }}
    
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, 
    QComboBox:focus, QDateEdit:focus, QTextEdit:focus {{
        border: 2px solid {ULTRA_MODERN_COLORS['primary']};
        background-color: white;
        box-shadow: 0 0 0 3px rgba(108, 99, 255, 0.1);
    }}
    
    QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, 
    QComboBox:hover, QDateEdit:hover {{
        border-color: {ULTRA_MODERN_COLORS['primary_light']};
    }}
    
    /* ============== COMBO BOX ============== */
    QComboBox::drop-down {{
        border: none;
        width: 30px;
    }}
    
    QComboBox::down-arrow {{
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 7px solid {ULTRA_MODERN_COLORS['primary']};
        margin-right: 10px;
    }}
    
    QComboBox QAbstractItemView {{
        background-color: white;
        border: 2px solid {ULTRA_MODERN_COLORS['border']};
        border-radius: 8px;
        selection-background-color: {ULTRA_MODERN_COLORS['primary']};
        selection-color: white;
        padding: 5px;
    }}
    
    /* ============== TABLE WIDGET ============== */
    QTableWidget {{
        background-color: {ULTRA_MODERN_COLORS['card']};
        border: none;
        border-radius: 15px;
        gridline-color: {ULTRA_MODERN_COLORS['border']};
        padding: 5px;
    }}
    
    QTableWidget::item {{
        padding: 12px 8px;
        border-bottom: 1px solid {ULTRA_MODERN_COLORS['border']};
        color: {ULTRA_MODERN_COLORS['text']};
    }}
    
    QTableWidget::item:selected {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_light']});
        color: white;
        border-radius: 5px;
    }}
    
    QTableWidget::item:hover {{
        background-color: {ULTRA_MODERN_COLORS['card_hover']};
    }}
    
    QHeaderView::section {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['gradient_start']}, 
            stop:1 {ULTRA_MODERN_COLORS['gradient_end']});
        color: white;
        padding: 12px 8px;
        border: none;
        font-weight: 700;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    
    QHeaderView::section:first {{
        border-top-left-radius: 10px;
    }}
    
    QHeaderView::section:last {{
        border-top-right-radius: 10px;
    }}
    
    /* ============== SCROLLBAR ============== */
    QScrollBar:vertical {{
        background: {ULTRA_MODERN_COLORS['bg']};
        width: 12px;
        border-radius: 6px;
        margin: 0px;
    }}
    
    QScrollBar::handle:vertical {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_light']});
        border-radius: 6px;
        min-height: 30px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background: {ULTRA_MODERN_COLORS['primary_dark']};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QScrollBar:horizontal {{
        background: {ULTRA_MODERN_COLORS['bg']};
        height: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:horizontal {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_light']});
        border-radius: 6px;
        min-width: 30px;
    }}
    
    /* ============== TAB WIDGET ============== */
    QTabWidget::pane {{
        border: none;
        background-color: {ULTRA_MODERN_COLORS['card']};
        border-radius: 15px;
        padding: 10px;
    }}
    
    QTabBar::tab {{
        background: transparent;
        color: {ULTRA_MODERN_COLORS['text_light']};
        padding: 12px 24px;
        margin-right: 5px;
        border: none;
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
        font-weight: 600;
        font-size: 13px;
    }}
    
    QTabBar::tab:selected {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_dark']});
        color: white;
    }}
    
    QTabBar::tab:hover:!selected {{
        background-color: {ULTRA_MODERN_COLORS['card_hover']};
        color: {ULTRA_MODERN_COLORS['primary']};
    }}
    
    /* ============== MENU BAR ============== */
    QMenuBar {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['gradient_start']}, 
            stop:1 {ULTRA_MODERN_COLORS['gradient_end']});
        color: white;
        padding: 5px;
        border-bottom: 3px solid {ULTRA_MODERN_COLORS['primary']};
    }}
    
    QMenuBar::item {{
        background: transparent;
        padding: 8px 16px;
        border-radius: 5px;
        margin: 2px;
    }}
    
    QMenuBar::item:selected {{
        background-color: rgba(255, 255, 255, 0.2);
    }}
    
    QMenu {{
        background-color: white;
        border: 2px solid {ULTRA_MODERN_COLORS['border']};
        border-radius: 10px;
        padding: 8px;
    }}
    
    QMenu::item {{
        padding: 10px 30px 10px 15px;
        border-radius: 5px;
        margin: 2px;
    }}
    
    QMenu::item:selected {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_light']});
        color: white;
    }}
    
    /* ============== LABELS ============== */
    QLabel {{
        color: {ULTRA_MODERN_COLORS['text']};
        background: transparent;
    }}
    
    QLabel#titleLabel {{
        font-size: 28px;
        font-weight: 800;
        color: white;
        background: transparent;
        text-transform: uppercase;
        letter-spacing: 2px;
    }}
    
    QLabel#subtitleLabel {{
        font-size: 14px;
        color: rgba(255, 255, 255, 0.9);
        background: transparent;
    }}
    
    QLabel#cardTitle {{
        font-size: 18px;
        font-weight: 700;
        color: {ULTRA_MODERN_COLORS['text']};
        padding: 10px;
    }}
    
    /* ============== FRAMES ============== */
    QFrame#card {{
        background-color: {ULTRA_MODERN_COLORS['card']};
        border-radius: 15px;
        border: 1px solid {ULTRA_MODERN_COLORS['border']};
        padding: 15px;
    }}
    
    QFrame#headerFrame {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['gradient_start']}, 
            stop:1 {ULTRA_MODERN_COLORS['gradient_end']});
        border: none;
        min-height: 100px;
    }}
    
    QFrame#sidebar {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {ULTRA_MODERN_COLORS['sidebar']}, 
            stop:1 #0F1419);
        border-right: 3px solid {ULTRA_MODERN_COLORS['primary']};
    }}
    
    /* ============== PROGRESS BAR ============== */
    QProgressBar {{
        background-color: {ULTRA_MODERN_COLORS['bg']};
        border: none;
        border-radius: 10px;
        text-align: center;
        color: white;
        font-weight: 700;
        height: 20px;
    }}
    
    QProgressBar::chunk {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['success']}, 
            stop:1 {ULTRA_MODERN_COLORS['accent']});
        border-radius: 10px;
    }}
    
    /* ============== DIALOG ============== */
    QDialog {{
        background-color: {ULTRA_MODERN_COLORS['bg']};
        border-radius: 15px;
    }}
    
    /* ============== GROUP BOX ============== */
    QGroupBox {{
        background-color: {ULTRA_MODERN_COLORS['card']};
        border: 2px solid {ULTRA_MODERN_COLORS['border']};
        border-radius: 12px;
        margin-top: 15px;
        padding-top: 15px;
        font-weight: 600;
        font-size: 14px;
    }}
    
    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 5px 15px;
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['primary']}, 
            stop:1 {ULTRA_MODERN_COLORS['primary_light']});
        color: white;
        border-radius: 8px;
        margin-left: 10px;
    }}
    
    /* ============== STATUS BAR ============== */
    QStatusBar {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['sidebar']}, 
            stop:1 #1F2C4A);
        color: white;
        border-top: 2px solid {ULTRA_MODERN_COLORS['primary']};
        padding: 5px;
    }}
    
    /* ============== TOOL TIP ============== */
    QToolTip {{
        background-color: {ULTRA_MODERN_COLORS['sidebar']};
        color: white;
        border: 2px solid {ULTRA_MODERN_COLORS['primary']};
        border-radius: 8px;
        padding: 8px;
        font-size: 12px;
    }}
    """

def get_ultra_modern_card_style():
    return f"""
        background-color: {ULTRA_MODERN_COLORS['card']};
        border-radius: 15px;
        border: none;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    """

def get_gradient_header_style():
    return f"""
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {ULTRA_MODERN_COLORS['gradient_start']}, 
            stop:1 {ULTRA_MODERN_COLORS['gradient_end']});
        border: none;
        border-radius: 15px;
        padding: 25px;
        color: white;
    """
