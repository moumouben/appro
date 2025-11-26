from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QTextEdit, QFormLayout, QMessageBox, QComboBox,
    QDateEdit, QSpinBox, QCheckBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.utils.localization import translator
from src.ui.theme import get_table_style
import math

class ReceiptsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.current_page = 1
        self.page_size = 10
        self.total_pages = 1
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("📥 " + translator.translate('receipts'))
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
        self.add_btn.clicked.connect(self.add_receipt)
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
        self.edit_btn.clicked.connect(self.edit_receipt)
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
        self.delete_btn.clicked.connect(self.delete_receipt)
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'ID',
            'Order ID',
            translator.translate('articles'),
            translator.translate('quantity'),
            translator.translate('reception_date'),
            translator.translate('quality_ok'),
            translator.translate('notes')
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setStyleSheet(get_table_style())
        layout.addWidget(self.table)
        
        # Pagination Controls
        pagination_layout = QHBoxLayout()
        pagination_layout.addStretch()
        
        self.prev_btn = QPushButton("◀ " + translator.translate('previous'))
        self.prev_btn.clicked.connect(self.prev_page)
        self.prev_btn.setStyleSheet("padding: 5px 10px;")
        pagination_layout.addWidget(self.prev_btn)
        
        self.page_label = QLabel(f"Page {self.current_page} / {self.total_pages}")
        self.page_label.setStyleSheet("font-weight: bold; margin: 0 10px;")
        pagination_layout.addWidget(self.page_label)
        
        self.next_btn = QPushButton(translator.translate('next') + " ▶")
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setStyleSheet("padding: 5px 10px;")
        pagination_layout.addWidget(self.next_btn)
        
        pagination_layout.addStretch()
        layout.addLayout(pagination_layout)
        
        self.setLayout(layout)
        self.load_data()
    
    def load_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Calculate total pages
        cursor.execute('SELECT COUNT(*) as count FROM receptions')
        total_records = cursor.fetchone()['count']
        self.total_pages = math.ceil(total_records / self.page_size)
        if self.total_pages < 1: self.total_pages = 1
        
        # Ensure current page is valid
        if self.current_page > self.total_pages:
            self.current_page = self.total_pages
        
        offset = (self.current_page - 1) * self.page_size
        
        cursor.execute(f'''
            SELECT r.*, a.nom as article_nom
            FROM receptions r
            JOIN articles a ON r.article_id = a.id
            ORDER BY r.date_reception DESC
            LIMIT {self.page_size} OFFSET {offset}
        ''')
        receipts = cursor.fetchall()
        conn.close()
        
        # Update pagination controls
        self.page_label.setText(f"Page {self.current_page} / {self.total_pages}")
        self.prev_btn.setEnabled(self.current_page > 1)
        self.next_btn.setEnabled(self.current_page < self.total_pages)
        
        self.table.setRowCount(len(receipts))
        for row, receipt in enumerate(receipts):
            self.table.setItem(row, 0, QTableWidgetItem(str(receipt['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(receipt['bon_commande_id'])))
            self.table.setItem(row, 2, QTableWidgetItem(str(receipt['article_nom'])))
            self.table.setItem(row, 3, QTableWidgetItem(str(receipt['quantite_reçue'])))
            self.table.setItem(row, 4, QTableWidgetItem(str(receipt['date_reception'])[:10]))
            qualite = 'OK' if receipt['qualite_ok'] else 'NOK'
            self.table.setItem(row, 5, QTableWidgetItem(qualite))
            notes = receipt['notes'] if receipt['notes'] else '-'
            self.table.setItem(row, 6, QTableWidgetItem(str(notes)))
        
        self.table.resizeColumnsToContents()
    
    def add_receipt(self):
        dialog = ReceiptDialog(self.db)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO receptions (bon_commande_id, article_id, quantite_reçue, qualite_ok, notes)
                VALUES (?, ?, ?, ?, ?)
            ''', (data['bon_commande_id'], data['article_id'], data['quantite'], 
                  data['qualite_ok'], data['notes']))
            conn.commit()
            
            cursor.execute('SELECT stock_actuel FROM articles WHERE id = ?', (data['article_id'],))
            current_stock = cursor.fetchone()['stock_actuel']
            new_stock = current_stock + data['quantite']
            cursor.execute('UPDATE articles SET stock_actuel = ? WHERE id = ?', 
                         (new_stock, data['article_id']))
            
            cursor.execute('INSERT INTO mouvement_stock (article_id, type_mouvement, quantite, reference, notes) VALUES (?, ?, ?, ?, ?)',
                         (data['article_id'], 'Réception', data['quantite'], f"Bon {data['bon_commande_id']}", data['notes']))
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, translator.translate('save'), 'Receipt added successfully!')
            self.load_data()
    
    def edit_receipt(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a receipt!')
            return
        
        QMessageBox.information(self, 'Edit', 'Edit functionality to be implemented!')
    
    def delete_receipt(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a receipt!')
            return
        
        if QMessageBox.question(self, 'Confirm', 'Delete this receipt?') == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, 'Delete', 'Delete functionality to be implemented!')
            QMessageBox.information(self, 'Delete', 'Delete functionality to be implemented!')
            self.load_data()
            
    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.load_data()
            
    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.load_data()
    
    def refresh_ui(self):
        # Update button texts
        self.add_btn.setText("➕ " + translator.translate('add'))
        self.edit_btn.setText("✏️ " + translator.translate('edit'))
        self.delete_btn.setText("🗑️ " + translator.translate('delete'))
        self.prev_btn.setText("◀ " + translator.translate('previous'))
        self.next_btn.setText(translator.translate('next') + " ▶")
        
        # Reload data
        self.load_data()

class ReceiptDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(translator.translate('add') + ' ' + translator.translate('receipts'))
        self.setGeometry(100, 100, 500, 400)
        
        layout = QFormLayout()
        
        self.bon_combo = QComboBox()
        orders = self.db.get_bons_commande('Confirmée')
        if not orders:
            orders = self.db.get_bons_commande()
        for order in orders:
            self.bon_combo.addItem(f"Bon #{order['id']} - {order['fournisseur_nom']}", order['id'])
        layout.addRow('Purchase Order:', self.bon_combo)
        
        self.article_combo = QComboBox()
        articles = self.db.get_articles()
        for article in articles:
            self.article_combo.addItem(article['nom'], article['id'])
        layout.addRow(translator.translate('articles') + ':', self.article_combo)
        
        self.quantite_spinbox = QSpinBox()
        self.quantite_spinbox.setMinimum(1)
        self.quantite_spinbox.setValue(1)
        layout.addRow(translator.translate('quantity') + ':', self.quantite_spinbox)
        
        self.date_reception = QDateEdit()
        self.date_reception.setDate(QDate.currentDate())
        layout.addRow(translator.translate('reception_date') + ':', self.date_reception)
        
        self.qualite_checkbox = QCheckBox()
        self.qualite_checkbox.setChecked(True)
        layout.addRow(translator.translate('quality_ok') + ':', self.qualite_checkbox)
        
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)
        layout.addRow(translator.translate('notes') + ':', self.notes_input)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton(translator.translate('save'))
        save_btn.clicked.connect(self.accept)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton(translator.translate('cancel'))
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addRow(button_layout)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'bon_commande_id': self.bon_combo.currentData(),
            'article_id': self.article_combo.currentData(),
            'quantite': self.quantite_spinbox.value(),
            'date_reception': self.date_reception.date().toString('yyyy-MM-dd'),
            'qualite_ok': self.qualite_checkbox.isChecked(),
            'notes': self.notes_input.toPlainText()
        }
