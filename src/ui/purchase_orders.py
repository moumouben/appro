from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QTextEdit, QFormLayout, QMessageBox, QComboBox,
    QDateEdit, QSpinBox, QDoubleSpinBox, QTabWidget
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.utils.localization import translator
from src.ui.theme import get_table_style

class PurchaseOrdersWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("📄 " + translator.translate('purchase_orders'))
        title.setFont(QFont('Segoe UI', 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #6366f1; margin-bottom: 10px;")
        layout.addWidget(title)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.add_btn = QPushButton("➕ " + translator.translate('add'))
        self.add_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.add_btn.setMinimumSize(120, 40)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        self.add_btn.clicked.connect(self.add_order)
        button_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("✏️ " + translator.translate('edit'))
        self.edit_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.edit_btn.setMinimumSize(120, 40)
        self.edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #6366f1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4f46e5;
            }
        """)
        self.edit_btn.clicked.connect(self.edit_order)
        button_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("🗑️ " + translator.translate('delete'))
        self.delete_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.delete_btn.setMinimumSize(120, 40)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dc2626;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_order)
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            'ID',
            translator.translate('supplier'),
            translator.translate('date'),
            translator.translate('total'),
            translator.translate('status'),
            translator.translate('notes')
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setStyleSheet(get_table_style())
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_data()
    
    def load_data(self):
        try:
            orders = self.db.get_bons_commande()
            self.table.setRowCount(len(orders))
            
            for row, order in enumerate(orders):
                self.table.setItem(row, 0, QTableWidgetItem(str(order['id'])))
                supplier_name = order['fournisseur_nom'] if order['fournisseur_nom'] else 'Unknown'
                self.table.setItem(row, 1, QTableWidgetItem(str(supplier_name)))
                date_val = str(order['date_commande'])[:10] if order['date_commande'] else ''
                self.table.setItem(row, 2, QTableWidgetItem(date_val))
                total_val = float(order['total'] or 0)
                self.table.setItem(row, 3, QTableWidgetItem(f"{total_val:.2f} DZD"))
                status_val = str(order['statut'] or '')
                self.table.setItem(row, 4, QTableWidgetItem(status_val))
                notes_val = str(order['notes']) if order['notes'] else '-'
                self.table.setItem(row, 5, QTableWidgetItem(notes_val))
            
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to load purchase orders: {str(e)}')
    
    def add_order(self):
        dialog = PurchaseOrderDialog(self.db)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            
            if not data['details']:
                QMessageBox.warning(self, 'Error', 'Please add at least one item!')
                return
            
            result = self.db.add_bon_commande(
                data['fournisseur_id'],
                data['details'],
                data['date_livraison'],
                data['notes']
            )
            if result:
                QMessageBox.information(self, translator.translate('save'), 'Purchase order created successfully!')
                self.load_data()
    
    def edit_order(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a purchase order!')
            return
        
        row = self.table.currentRow()
        order_id = int(self.table.item(row, 0).text())
        
        dialog = EditOrderDialog(self.db, order_id)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                self.db.update_bon_commande_status(order_id, data['statut'], data['notes'])
                QMessageBox.information(self, 'Success', 'Purchase order updated successfully!')
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to update order: {str(e)}')
    
    def delete_order(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a purchase order!')
            return
        
        row = self.table.currentRow()
        order_id = int(self.table.item(row, 0).text())
        
        if QMessageBox.question(self, 'Confirm', 'Delete this purchase order?') == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_bon_commande(order_id)
                QMessageBox.information(self, 'Success', 'Purchase order deleted successfully!')
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to delete order: {str(e)}')
    
    def refresh_ui(self):
        # Update button texts  
        self.add_btn.setText("➕ " + translator.translate('add'))
        self.edit_btn.setText("✏️ " + translator.translate('edit'))
        self.delete_btn.setText("🗑️ " + translator.translate('delete'))
        
        # Reload data
        self.load_data()

class PurchaseOrderDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.details_list = []
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(translator.translate('add') + ' ' + translator.translate('purchase_orders'))
        self.setGeometry(100, 100, 600, 500)
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.fournisseur_combo = QComboBox()
        suppliers = self.db.get_fournisseurs()
        for supplier in suppliers:
            self.fournisseur_combo.addItem(supplier['nom'], supplier['id'])
        form_layout.addRow(translator.translate('supplier') + ':', self.fournisseur_combo)
        
        self.date_livraison = QDateEdit()
        self.date_livraison.setDate(QDate.currentDate())
        form_layout.addRow(translator.translate('date') + ':', self.date_livraison)
        
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        form_layout.addRow(translator.translate('notes') + ':', self.notes_input)
        
        layout.addLayout(form_layout)
        
        details_label = QLabel(translator.translate('articles'))
        details_label.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        layout.addWidget(details_label)
        
        add_detail_layout = QHBoxLayout()
        
        self.article_combo = QComboBox()
        articles = self.db.get_articles()
        for article in articles:
            self.article_combo.addItem(article['nom'], article['id'])
        add_detail_layout.addWidget(self.article_combo)
        
        self.quantite_spinbox = QSpinBox()
        self.quantite_spinbox.setMinimum(1)
        self.quantite_spinbox.setValue(1)
        add_detail_layout.addWidget(QLabel(translator.translate('quantity') + ':'))
        add_detail_layout.addWidget(self.quantite_spinbox)
        
        self.prix_spinbox = QDoubleSpinBox()
        self.prix_spinbox.setDecimals(2)
        add_detail_layout.addWidget(QLabel(translator.translate('unit_price') + ':'))
        add_detail_layout.addWidget(self.prix_spinbox)
        
        add_detail_btn = QPushButton(translator.translate('add'))
        add_detail_btn.clicked.connect(self.add_detail)
        add_detail_layout.addWidget(add_detail_btn)
        
        layout.addLayout(add_detail_layout)
        
        self.details_table = QTableWidget()
        self.details_table.setColumnCount(4)
        self.details_table.setHorizontalHeaderLabels([
            translator.translate('articles'),
            translator.translate('quantity'),
            translator.translate('unit_price'),
            translator.translate('total')
        ])
        self.details_table.verticalHeader().setDefaultSectionSize(50)
        self.details_table.setStyleSheet(get_table_style())
        layout.addWidget(self.details_table)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton(translator.translate('save'))
        save_btn.clicked.connect(self.accept)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton(translator.translate('cancel'))
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def add_detail(self):
        article_id = self.article_combo.currentData()
        quantite = self.quantite_spinbox.value()
        prix = self.prix_spinbox.value()
        
        self.details_list.append((article_id, quantite, prix))
        
        article_name = self.article_combo.currentText()
        total = quantite * prix
        
        row = self.details_table.rowCount()
        self.details_table.insertRow(row)
        self.details_table.setItem(row, 0, QTableWidgetItem(article_name))
        self.details_table.setItem(row, 1, QTableWidgetItem(str(quantite)))
        self.details_table.setItem(row, 2, QTableWidgetItem(f"{prix:.2f}"))
        self.details_table.setItem(row, 3, QTableWidgetItem(f"{total:.2f}"))
        
        self.details_table.resizeColumnsToContents()
    
    def get_data(self):
        return {
            'fournisseur_id': self.fournisseur_combo.currentData(),
            'date_livraison': self.date_livraison.date().toString('yyyy-MM-dd'),
            'notes': self.notes_input.toPlainText(),
            'details': self.details_list
        }


class EditOrderDialog(QDialog):
    def __init__(self, db, order_id):
        super().__init__()
        self.db = db
        self.order_id = order_id
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(translator.translate('edit') + ' ' + translator.translate('purchase_orders'))
        self.setGeometry(100, 100, 400, 300)
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        status_label = QLabel(translator.translate('status') + ':')
        self.status_combo = QComboBox()
        self.status_combo.addItems(['Brouillon', 'Confirmée', 'Livrée', 'Annulée'])
        form_layout.addRow(status_label, self.status_combo)
        
        notes_label = QLabel(translator.translate('notes') + ':')
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)
        form_layout.addRow(notes_label, self.notes_input)
        
        layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton(translator.translate('save'))
        save_btn.clicked.connect(self.accept)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton(translator.translate('cancel'))
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'statut': self.status_combo.currentText(),
            'notes': self.notes_input.toPlainText()
        }
