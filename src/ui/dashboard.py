from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QGroupBox, QGridLayout, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from src.utils.localization import translator

class DashboardWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        
        self.colors = {
            'primary': '#6366f1',
            'primary_light': '#e0e7ff',
            'primary_dark': '#4f46e5',
            'secondary': '#10b981',
            'accent': '#f59e0b',
            'danger': '#ef4444',
            'warning': '#f97316',
            'success': '#059669',
            'bg': '#f9fafb',
            'bg_light': '#ffffff',
            'fg': '#1f2937',
            'fg_light': '#6b7280',
            'border': '#e5e7eb',
            'border_light': '#f3f4f6',
        }
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(25)

        title_frame = QFrame()
        title_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 rgba(99, 102, 241, 0.1),
                                          stop:1 rgba(16, 185, 129, 0.05));
                border-radius: 12px;
                padding: 0px;
            }}
        """)
        title_layout = QVBoxLayout(title_frame)
        title_layout.setContentsMargins(20, 15, 20, 15)
        
        title = QLabel("📊 " + translator.translate('dashboard'))
        title.setFont(QFont('Segoe UI', 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {self.colors['primary']}; margin-bottom: 5px;")
        title_layout.addWidget(title)
        
        subtitle = QLabel("Welcome to your supply management dashboard")
        subtitle.setFont(QFont('Segoe UI', 11))
        subtitle.setStyleSheet(f"color: {self.colors['fg_light']};")
        title_layout.addWidget(subtitle)
        
        layout.addWidget(title_frame)

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        stats_layout.setContentsMargins(0, 0, 0, 0)

        self.low_stock_label = self.create_stat_box(
            "⚠️ " + translator.translate('low_stock_alert'),
            "0",
            self.colors['warning'],
            '#fff3e0'
        )
        stats_layout.addWidget(self.low_stock_label, 1)

        self.pending_orders_label = self.create_stat_box(
            "⏳ " + translator.translate('pending_approvals'),
            "0",
            self.colors['accent'],
            '#fffde7'
        )
        stats_layout.addWidget(self.pending_orders_label, 1)

        layout.addLayout(stats_layout)

        low_stock_frame = QFrame()
        low_stock_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {self.colors['bg_light']};
                border: 1px solid {self.colors['border_light']};
                border-radius: 12px;
                padding: 0px;
            }}
        """)
        low_stock_layout = QVBoxLayout(low_stock_frame)
        low_stock_layout.setContentsMargins(20, 20, 20, 20)
        low_stock_layout.setSpacing(15)

        low_stock_title = QLabel("⚠️ " + translator.translate('low_stock_alert'))
        low_stock_title.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        low_stock_title.setStyleSheet(f"color: {self.colors['danger']}; margin-bottom: 0px;")
        low_stock_layout.addWidget(low_stock_title)

        self.low_stock_table = QTableWidget()
        self.low_stock_table.setColumnCount(5)
        self.low_stock_table.setHorizontalHeaderLabels([
            translator.translate('code'),
            translator.translate('name'),
            translator.translate('current_stock'),
            translator.translate('min_stock'),
            translator.translate('supplier')
        ])
        self.low_stock_table.setMaximumHeight(300)
        self.low_stock_table.setAlternatingRowColors(True)
        self.low_stock_table.horizontalHeader().setStretchLastSection(True)
        self.low_stock_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {self.colors['bg_light']};
                gridline-color: {self.colors['border_light']};
                border: none;
                border-radius: 8px;
                selection-background-color: {self.colors['primary_light']};
                selection-color: {self.colors['primary']};
                font-size: 12px;
            }}
            QHeaderView::section {{
                background-color: {self.colors['primary_light']};
                color: {self.colors['primary']};
                padding: 12px;
                border: none;
                border-bottom: 2px solid {self.colors['danger']};
                font-weight: bold;
                font-size: 12px;
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {self.colors['border_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {self.colors['primary_light']};
                color: {self.colors['primary']};
            }}
        """)
        low_stock_layout.addWidget(self.low_stock_table)
        layout.addWidget(low_stock_frame)

        pending_frame = QFrame()
        pending_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {self.colors['bg_light']};
                border: 1px solid {self.colors['border_light']};
                border-radius: 12px;
                padding: 0px;
            }}
        """)
        pending_layout = QVBoxLayout(pending_frame)
        pending_layout.setContentsMargins(20, 20, 20, 20)
        pending_layout.setSpacing(15)

        pending_title = QLabel("⏳ " + translator.translate('pending_approvals'))
        pending_title.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        pending_title.setStyleSheet(f"color: {self.colors['warning']}; margin-bottom: 0px;")
        pending_layout.addWidget(pending_title)

        self.pending_table = QTableWidget()
        self.pending_table.setColumnCount(5)
        self.pending_table.setHorizontalHeaderLabels([
            'ID',
            translator.translate('supplier'),
            translator.translate('date'),
            translator.translate('total'),
            translator.translate('status')
        ])
        self.pending_table.setMaximumHeight(300)
        self.pending_table.setAlternatingRowColors(True)
        self.pending_table.horizontalHeader().setStretchLastSection(True)
        self.pending_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {self.colors['bg_light']};
                gridline-color: {self.colors['border_light']};
                border: none;
                border-radius: 8px;
                selection-background-color: {self.colors['primary_light']};
                selection-color: {self.colors['primary']};
                font-size: 12px;
            }}
            QHeaderView::section {{
                background-color: {self.colors['primary_light']};
                color: {self.colors['primary']};
                padding: 12px;
                border: none;
                border-bottom: 2px solid {self.colors['warning']};
                font-weight: bold;
                font-size: 12px;
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {self.colors['border_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {self.colors['primary_light']};
                color: {self.colors['primary']};
            }}
        """)
        pending_layout.addWidget(self.pending_table)
        layout.addWidget(pending_frame)

        layout.addStretch()

        self.setLayout(layout)
        self.load_data()
    
    def create_stat_box(self, title, value, color, bg_color):
        box = QFrame()
        box.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 {bg_color},
                                          stop:1 rgba(255, 255, 255, 0.5));
                border: 2px solid {color};
                border-radius: 16px;
                padding: 0px;
            }}
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Medium))
        title_label.setStyleSheet(f"color: {self.colors['fg_light']};")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setWordWrap(True)  # Enable word wrap
        layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setFont(QFont('Segoe UI', 32, QFont.Weight.Bold))
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setStyleSheet(f"color: {color};")
        layout.addWidget(value_label)

        box.setLayout(layout)
        box.setMinimumHeight(120)
        
        return box
    
    def load_data(self):
        low_stock_items = self.db.get_low_stock_items()
        
        self.low_stock_table.setRowCount(len(low_stock_items))
        for row, item in enumerate(low_stock_items):
            self.low_stock_table.setItem(row, 0, QTableWidgetItem(str(item['code'])))
            self.low_stock_table.setItem(row, 1, QTableWidgetItem(str(item['nom'])))
            self.low_stock_table.setItem(row, 2, QTableWidgetItem(str(item['stock_actuel'])))
            self.low_stock_table.setItem(row, 3, QTableWidgetItem(str(item['stock_min'])))
            fournisseur = item['fournisseur_nom'] if item['fournisseur_nom'] else '-'
            self.low_stock_table.setItem(row, 4, QTableWidgetItem(fournisseur))
        
        pending_orders = self.db.get_bons_commande('Brouillon')
        
        self.pending_table.setRowCount(len(pending_orders))
        for row, order in enumerate(pending_orders):
            self.pending_table.setItem(row, 0, QTableWidgetItem(str(order['id'])))
            self.pending_table.setItem(row, 1, QTableWidgetItem(str(order['fournisseur_nom'])))
            self.pending_table.setItem(row, 2, QTableWidgetItem(str(order['date_commande'])[:10]))
            self.pending_table.setItem(row, 3, QTableWidgetItem(f"{order['total']:.2f} DZD"))
            self.pending_table.setItem(row, 4, QTableWidgetItem(str(order['statut'])))
        
        self.low_stock_label.findChildren(QLabel)[1].setText(str(len(low_stock_items)))
        self.pending_orders_label.findChildren(QLabel)[1].setText(str(len(pending_orders)))
        
        from PyQt6.QtWidgets import QHeaderView
        
        # Better column sizing for low stock table
        self.low_stock_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.low_stock_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.low_stock_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.low_stock_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.low_stock_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        
        # Better column sizing for pending table
        self.pending_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.pending_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.pending_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.pending_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.pending_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
    
    def refresh_ui(self):
        self.load_data()
