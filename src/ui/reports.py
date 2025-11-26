from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QTabWidget, QLabel, QComboBox, QDateEdit, QMessageBox, QCheckBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from src.utils.localization import translator
from src.utils.currency import format_currency
from datetime import datetime, timedelta
import openpyxl
from openpyxl.utils import get_column_letter
from src.ui.theme import get_table_style

class ReportsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("📈 " + translator.translate('reports'))
        title.setFont(QFont('Segoe UI', 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #6366f1; margin-bottom: 10px;")
        layout.addWidget(title)
        
        self.tabs = QTabWidget()
        
        self.inventory_tab = self.create_inventory_tab()
        self.movements_tab = self.create_movements_tab()
        self.suppliers_tab = self.create_suppliers_tab()
        
        self.tabs.addTab(self.inventory_tab, translator.translate('inventory'))
        self.tabs.addTab(self.movements_tab, translator.translate('movements'))
        self.tabs.addTab(self.suppliers_tab, translator.translate('suppliers'))
        
        layout.addWidget(self.tabs)
        
        self.setLayout(layout)
    
    def create_inventory_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        button_layout = QHBoxLayout()
        export_btn = QPushButton(translator.translate('export'))
        export_btn.clicked.connect(self.export_inventory)
        button_layout.addWidget(export_btn)
        
        self.include_inactive_checkbox = QCheckBox(translator.translate('include_inactive'))
        self.include_inactive_checkbox.stateChanged.connect(self.load_inventory_data)
        button_layout.addWidget(self.include_inactive_checkbox)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(9)
        self.inventory_table.setHorizontalHeaderLabels([
            translator.translate('code'),
            translator.translate('name'),
            translator.translate('unit'),
            translator.translate('current_stock'),
            translator.translate('min_stock'),
            translator.translate('max_stock'),
            translator.translate('unit_price'),
            translator.translate('price_total'),
            translator.translate('supplier')
        ])
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.inventory_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.inventory_table.setAlternatingRowColors(True)
        self.inventory_table.verticalHeader().setDefaultSectionSize(50)
        self.inventory_table.setStyleSheet(get_table_style())
        layout.addWidget(self.inventory_table)
        
        self.load_inventory_data()
        
        widget.setLayout(layout)
        return widget
    
    def create_movements_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel(translator.translate('articles') + ':'))
        
        self.article_filter = QComboBox()
        self.article_filter.addItem('All', None)
        include_inactive = self.include_inactive_checkbox.isChecked() if hasattr(self, 'include_inactive_checkbox') else False
        articles = self.db.get_articles(actif_only=not include_inactive)
        for article in articles:
            self.article_filter.addItem(article['nom'], article['id'])
        self.article_filter.currentIndexChanged.connect(self.load_movements_data)
        filter_layout.addWidget(self.article_filter)
        
        filter_layout.addSpacing(20)
        filter_layout.addWidget(QLabel('From:'))
        
        self.from_date = QDateEdit()
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        self.from_date.dateChanged.connect(self.load_movements_data)
        filter_layout.addWidget(self.from_date)
        
        filter_layout.addWidget(QLabel('To:'))
        
        self.to_date = QDateEdit()
        self.to_date.setDate(QDate.currentDate())
        self.to_date.dateChanged.connect(self.load_movements_data)
        filter_layout.addWidget(self.to_date)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        self.movements_table = QTableWidget()
        self.movements_table.setColumnCount(6)
        self.movements_table.setHorizontalHeaderLabels([
            translator.translate('articles'),
            'Type',
            translator.translate('quantity'),
            translator.translate('date'),
            'Reference',
            translator.translate('notes')
        ])
        self.movements_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.movements_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.movements_table.setAlternatingRowColors(True)
        self.movements_table.verticalHeader().setDefaultSectionSize(50)
        self.movements_table.setStyleSheet(get_table_style())
        layout.addWidget(self.movements_table)
        
        self.load_movements_data()
        
        widget.setLayout(layout)
        return widget
    
    def create_suppliers_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        button_layout = QHBoxLayout()
        export_btn = QPushButton(translator.translate('export'))
        export_btn.clicked.connect(self.export_suppliers)
        button_layout.addWidget(export_btn)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.suppliers_table = QTableWidget()
        self.suppliers_table.setColumnCount(5)
        self.suppliers_table.setHorizontalHeaderLabels([
            translator.translate('name'),
            translator.translate('address'),
            translator.translate('phone'),
            translator.translate('email'),
            'Orders'
        ])
        self.suppliers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.suppliers_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.suppliers_table.setAlternatingRowColors(True)
        self.suppliers_table.verticalHeader().setDefaultSectionSize(50)
        self.suppliers_table.setStyleSheet(get_table_style())
        layout.addWidget(self.suppliers_table)
        
        self.load_suppliers_data()
        
        widget.setLayout(layout)
        return widget
    
    def load_inventory_data(self):
        include_inactive = getattr(self, 'include_inactive_checkbox', None) and self.include_inactive_checkbox.isChecked()
        articles = self.db.get_articles(actif_only=(not include_inactive))
        
        self.inventory_table.setRowCount(len(articles) + 1)
        total_value = 0
        
        for row, article in enumerate(articles):
            self.inventory_table.setItem(row, 0, QTableWidgetItem(str(article['code'])))
            self.inventory_table.setItem(row, 1, QTableWidgetItem(str(article['nom'])))
            self.inventory_table.setItem(row, 2, QTableWidgetItem(str(article['unite'] or 'Pièce')))
            self.inventory_table.setItem(row, 3, QTableWidgetItem(str(article['stock_actuel'])))
            self.inventory_table.setItem(row, 4, QTableWidgetItem(str(article['stock_min'])))
            self.inventory_table.setItem(row, 5, QTableWidgetItem(str(article['stock_max'])))
            # Safe formatting for unit and total price
            try:
                prix_unitaire = float(article['prix_unitaire'] or 0)
            except Exception:
                prix_unitaire = 0.0
            item_unit = QTableWidgetItem(format_currency(prix_unitaire))
            item_unit.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.inventory_table.setItem(row, 6, item_unit)

            try:
                stock_actuel = float(article['stock_actuel'] or 0)
            except Exception:
                stock_actuel = 0.0
            prix_total = prix_unitaire * stock_actuel
            item_total = QTableWidgetItem(format_currency(prix_total))
            item_total.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.inventory_table.setItem(row, 7, item_total)
            
            fournisseur = article['fournisseur_nom'] if article['fournisseur_nom'] else '-'
            self.inventory_table.setItem(row, 8, QTableWidgetItem(fournisseur))
            
            total_value += prix_total
        
        total_row = len(articles)
        total_item = QTableWidgetItem(translator.translate('total'))
        total_item.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        total_item.setBackground(QColor("#6366f1"))
        total_item.setForeground(QColor("white"))
        total_item.setTextAlignment(Qt.AlignCenter)
        self.inventory_table.setItem(total_row, 6, total_item)
        
        total_amount = QTableWidgetItem(f"{total_value:.2f} DZD")
        total_amount.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        total_amount.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        total_amount.setBackground(QColor("#10b981"))
        total_amount.setForeground(QColor("white"))
        self.inventory_table.setItem(total_row, 7, total_amount)
        
        for col in range(9):
            total_cell = self.inventory_table.item(total_row, col)
            if total_cell and col not in [6, 7]:
                total_cell.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
                total_cell.setBackground(QColor("#f3f4f6"))
                total_cell.setForeground(QColor("#1f2937"))
        
        self.inventory_table.resizeColumnsToContents()
    
    def load_movements_data(self):
        article_id = self.article_filter.currentData()
        from_date = self.from_date.date().toString('yyyy-MM-dd')
        to_date = self.to_date.date().toString('yyyy-MM-dd')
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if article_id:
            cursor.execute('''
                SELECT m.*, a.nom as article_nom
                FROM mouvement_stock m
                JOIN articles a ON m.article_id = a.id
                WHERE m.article_id = ? AND DATE(m.date_mouvement) BETWEEN ? AND ?
                ORDER BY m.date_mouvement DESC
            ''', (article_id, from_date, to_date))
        else:
            cursor.execute('''
                SELECT m.*, a.nom as article_nom
                FROM mouvement_stock m
                JOIN articles a ON m.article_id = a.id
                WHERE DATE(m.date_mouvement) BETWEEN ? AND ?
                ORDER BY m.date_mouvement DESC
            ''', (from_date, to_date))
        
        movements = cursor.fetchall()
        conn.close()
        
        self.movements_table.setRowCount(len(movements))
        for row, movement in enumerate(movements):
            self.movements_table.setItem(row, 0, QTableWidgetItem(str(movement['article_nom'])))
            self.movements_table.setItem(row, 1, QTableWidgetItem(str(movement['type_mouvement'])))
            self.movements_table.setItem(row, 2, QTableWidgetItem(str(movement['quantite'])))
            self.movements_table.setItem(row, 3, QTableWidgetItem(str(movement['date_mouvement'])[:10]))
            reference = movement['reference'] if movement['reference'] else '-'
            self.movements_table.setItem(row, 4, QTableWidgetItem(str(reference)))
            notes = movement['notes'] if movement['notes'] else '-'
            self.movements_table.setItem(row, 5, QTableWidgetItem(str(notes)))
        
        self.movements_table.resizeColumnsToContents()
    
    def load_suppliers_data(self):
        suppliers = self.db.get_fournisseurs()
        
        self.suppliers_table.setRowCount(len(suppliers))
        for row, supplier in enumerate(suppliers):
            self.suppliers_table.setItem(row, 0, QTableWidgetItem(str(supplier['nom'])))
            self.suppliers_table.setItem(row, 1, QTableWidgetItem(str(supplier['adresse'] or '-')))
            self.suppliers_table.setItem(row, 2, QTableWidgetItem(str(supplier['telephone'] or '-')))
            self.suppliers_table.setItem(row, 3, QTableWidgetItem(str(supplier['email'] or '-')))
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) as count FROM bons_commande WHERE fournisseur_id = ?', (supplier['id'],))
            order_count = cursor.fetchone()['count']
            conn.close()
            
            self.suppliers_table.setItem(row, 4, QTableWidgetItem(str(order_count)))
        
        self.suppliers_table.resizeColumnsToContents()
    
    def export_inventory(self):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            
            wb = Workbook()
            ws = wb.active
            ws.title = 'Inventory'
            
            headers = [
                translator.translate('code'),
                translator.translate('name'),
                translator.translate('unit'),
                translator.translate('current_stock'),
                translator.translate('min_stock'),
                translator.translate('max_stock'),
                translator.translate('unit_price'),
                translator.translate('price_total'),
                translator.translate('supplier')
            ]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.value = header
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color='6366F1', end_color='6366F1', fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            include_inactive = getattr(self, 'include_inactive_checkbox', None) and self.include_inactive_checkbox.isChecked()
            articles = self.db.get_articles(actif_only=(not include_inactive))
            total_value = 0
            for row, article in enumerate(articles, 2):
                ws.cell(row=row, column=1).value = article['code']
                ws.cell(row=row, column=2).value = article['nom']
                ws.cell(row=row, column=3).value = article['unite']
                ws.cell(row=row, column=4).value = article['stock_actuel']
                ws.cell(row=row, column=5).value = article['stock_min']
                ws.cell(row=row, column=6).value = article['stock_max']
                ws.cell(row=row, column=7).value = article['prix_unitaire']
                
                prix_total = article['stock_actuel'] * article['prix_unitaire']
                ws.cell(row=row, column=8).value = prix_total
                total_value += prix_total
                
                ws.cell(row=row, column=9).value = article['fournisseur_nom'] or '-'
                
                if row % 2 == 0:
                    for col in range(1, 10):
                        ws.cell(row=row, column=col).fill = PatternFill(start_color='F3F4F6', end_color='F3F4F6', fill_type='solid')
            
            total_row = len(articles) + 2
            ws.cell(row=total_row, column=7).value = 'TOTAL'
            ws.cell(row=total_row, column=7).font = Font(bold=True, color='FFFFFF')
            ws.cell(row=total_row, column=7).fill = PatternFill(start_color='6366F1', end_color='6366F1', fill_type='solid')
            
            ws.cell(row=total_row, column=8).value = total_value
            ws.cell(row=total_row, column=8).font = Font(bold=True, color='FFFFFF')
            ws.cell(row=total_row, column=8).fill = PatternFill(start_color='10B981', end_color='10B981', fill_type='solid')
            
            for col in range(1, 9):
                col_letter = get_column_letter(col)
                ws.column_dimensions[col_letter].width = 18
            
            filename = f"Inventory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            wb.save(filename)
            
            QMessageBox.information(self, 'Success', f'Inventory exported to {filename}')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Export failed: {str(e)}')
    
    def export_suppliers(self):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            
            wb = Workbook()
            ws = wb.active
            ws.title = 'Suppliers'
            
            headers = ['Name', 'Address', 'Phone', 'Email', 'Orders']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.value = header
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color='6366F1', end_color='6366F1', fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            suppliers = self.db.get_fournisseurs()
            for row, supplier in enumerate(suppliers, 2):
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute('SELECT COUNT(*) as count FROM bons_commande WHERE fournisseur_id = ?', (supplier['id'],))
                order_count = cursor.fetchone()['count']
                conn.close()
                
                ws.cell(row=row, column=1).value = supplier['nom']
                ws.cell(row=row, column=2).value = supplier['adresse'] or '-'
                ws.cell(row=row, column=3).value = supplier['telephone'] or '-'
                ws.cell(row=row, column=4).value = supplier['email'] or '-'
                ws.cell(row=row, column=5).value = order_count
                
                if row % 2 == 0:
                    for col in range(1, 6):
                        ws.cell(row=row, column=col).fill = PatternFill(start_color='F3F4F6', end_color='F3F4F6', fill_type='solid')
            
            for col in range(1, 6):
                col_letter = get_column_letter(col)
                ws.column_dimensions[col_letter].width = 18
            
            filename = f"Suppliers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            wb.save(filename)
            
            QMessageBox.information(self, 'Success', f'Suppliers exported to {filename}')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Export failed: {str(e)}')
    
    def refresh_ui(self):
        self.load_inventory_data()
        self.load_movements_data()
        self.load_suppliers_data()
