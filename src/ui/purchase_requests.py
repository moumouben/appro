from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QTextEdit, QFormLayout, QMessageBox, QComboBox,
    QDateEdit, QSpinBox, QFrame, QGroupBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.utils.localization import translator
from src.ui.theme import get_table_style

class PurchaseRequestsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header section with title and actions
        header_layout = QHBoxLayout()

        title = QLabel("🛒 " + translator.translate('purchase_requests'))
        title.setFont(QFont('Segoe UI', 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #6366f1; margin-bottom: 10px;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Action buttons in a group
        actions_group = QGroupBox()
        actions_group.setStyleSheet("""
            QGroupBox {
                border: none;
                background-color: transparent;
            }
        """)
        actions_layout = QHBoxLayout(actions_group)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(10)

        self.add_btn = QPushButton("➕ " + translator.translate('add'))
        self.add_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.add_btn.setMinimumSize(120, 40)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
                QPushButton:hover {
                    background-color: #229954;
            }
                QPushButton:pressed {
                    background-color: #1e8449;
            }
        """)
        self.add_btn.clicked.connect(self.add_request)
        actions_layout.addWidget(self.add_btn)

        self.edit_btn = QPushButton("✏️ " + translator.translate('edit'))
        self.edit_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.edit_btn.setMinimumSize(120, 40)
        self.edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
                QPushButton:hover {
                    background-color: #2980b9;
            }
                QPushButton:pressed {
                    background-color: #21618c;
            }
        """)
        self.edit_btn.clicked.connect(self.edit_request)
        actions_layout.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("🗑️ " + translator.translate('delete'))
        self.delete_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.delete_btn.setMinimumSize(120, 40)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
                QPushButton:hover {
                    background-color: #c0392b;
            }
                QPushButton:pressed {
                    background-color: #a93226;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_request)
        actions_layout.addWidget(self.delete_btn)

        self.approve_btn = QPushButton("✅ Approve")
        self.approve_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.approve_btn.setMinimumSize(120, 40)
        self.approve_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
                QPushButton:hover {
                    background-color: #e67e22;
            }
                QPushButton:pressed {
                    background-color: #d35400;
            }
        """)
        self.approve_btn.clicked.connect(self.approve_request)
        actions_layout.addWidget(self.approve_btn)

        header_layout.addWidget(actions_group)
        layout.addLayout(header_layout)

        # Table section
        table_frame = QFrame()
        table_frame.setFrameStyle(QFrame.Shape.Box)
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e1e8ed;
                border-radius: 10px;
                padding: 5px;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(10, 10, 10, 10)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'ID',
            translator.translate('articles'),
            translator.translate('quantity'),
            translator.translate('requester'),
            translator.translate('date'),
            translator.translate('status'),
            translator.translate('notes')
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setStyleSheet(get_table_style())
        table_layout.addWidget(self.table)

        layout.addWidget(table_frame)

        self.setLayout(layout)
        self.load_data()
    
    def load_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT d.*, a.nom as article_nom
            FROM demandes_achat d
            JOIN articles a ON d.article_id = a.id
            ORDER BY d.date_demande DESC
        ''')
        requests = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(len(requests))
        for row, request in enumerate(requests):
            self.table.setItem(row, 0, QTableWidgetItem(str(request['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(request['article_nom'])))
            self.table.setItem(row, 2, QTableWidgetItem(str(request['quantite'])))
            self.table.setItem(row, 3, QTableWidgetItem(str(request['demandeur'] or '-')))
            self.table.setItem(row, 4, QTableWidgetItem(str(request['date_demande'])[:10]))
            self.table.setItem(row, 5, QTableWidgetItem(str(request['statut'])))
            notes = request['notes'] if request['notes'] else '-'
            self.table.setItem(row, 6, QTableWidgetItem(str(notes)))
        
        self.table.resizeColumnsToContents()
    
    def add_request(self):
        dialog = PurchaseRequestDialog(self.db)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO demandes_achat (article_id, quantite, demandeur, notes, statut)
                VALUES (?, ?, ?, ?, 'En attente')
            ''', (data['article_id'], data['quantite'], data['demandeur'], data['notes']))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, translator.translate('save'), 'Purchase request created successfully!')
            self.load_data()
    
    def edit_request(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a purchase request!')
            return
        
        QMessageBox.information(self, 'Edit', 'Edit functionality to be implemented!')
    
    def delete_request(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a purchase request!')
            return
        
        if QMessageBox.question(self, 'Confirm', 'Delete this purchase request?') == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, 'Delete', 'Delete functionality to be implemented!')
            self.load_data()
    
    def approve_request(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a purchase request!')
            return
        
        row = self.table.row(selected[0])
        request_id = int(self.table.item(row, 0).text())
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE demandes_achat SET statut = ? WHERE id = ?', ('Approuvée', request_id))
        conn.commit()
        conn.close()
        
        QMessageBox.information(self, 'Success', 'Purchase request approved!')
        self.load_data()
    
    def refresh_ui(self):
        # Update button texts
        self.add_btn.setText("➕ " + translator.translate('add'))
        self.edit_btn.setText("✏️ " + translator.translate('edit'))
        self.delete_btn.setText("🗑️ " + translator.translate('delete'))
        
        # Reload data
        self.load_data()

class PurchaseRequestDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(translator.translate('add') + ' ' + translator.translate('purchase_requests'))
        self.setGeometry(100, 100, 550, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
                border-radius: 15px;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Title
        title = QLabel(self.windowTitle())
        title.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)

        # Form container
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e1e8ed;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        form_layout = QFormLayout(form_frame)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(20, 20, 20, 20)

        # Form fields with modern styling
        self.article_combo = QComboBox()
        articles = self.db.get_articles()
        for article in articles:
            self.article_combo.addItem(article['nom'], article['id'])
        self.article_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
                min-width: 120px;
            }
            QComboBox:focus {
                border-color: #3498db;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
        """)
        form_layout.addRow(translator.translate('articles') + ':', self.article_combo)

        self.quantite_spinbox = QSpinBox()
        self.quantite_spinbox.setMinimum(1)
        self.quantite_spinbox.setValue(1)
        self.quantite_spinbox.setStyleSheet("""
            QSpinBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QSpinBox:focus {
                border-color: #3498db;
            }
        """)
        form_layout.addRow(translator.translate('quantity') + ':', self.quantite_spinbox)

        self.demandeur_input = QLineEdit()
        self.demandeur_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        form_layout.addRow(translator.translate('requester') + ':', self.demandeur_input)

        self.date_demande = QDateEdit()
        self.date_demande.setDate(QDate.currentDate())
        self.date_demande.setStyleSheet("""
            QDateEdit {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QDateEdit:focus {
                border-color: #3498db;
            }
        """)
        form_layout.addRow(translator.translate('date') + ':', self.date_demande)

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        self.notes_input.setStyleSheet("""
            QTextEdit {
                padding: 10px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QTextEdit:focus {
                border-color: #3498db;
            }
        """)
        form_layout.addRow(translator.translate('notes') + ':', self.notes_input)

        layout.addWidget(form_frame)

        # Buttons section
        buttons_frame = QFrame()
        buttons_frame.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        buttons_layout = QHBoxLayout(buttons_frame)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(15)

        save_btn = QPushButton("💾 " + translator.translate('save'))
        save_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        save_btn.setMinimumSize(120, 40)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """)
        save_btn.clicked.connect(self.accept)
        buttons_layout.addWidget(save_btn)

        cancel_btn = QPushButton("❌ " + translator.translate('cancel'))
        cancel_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        cancel_btn.setMinimumSize(120, 40)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
            QPushButton:pressed {
                background-color: #6c7b7d;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)

        layout.addWidget(buttons_frame, alignment=Qt.AlignCenter)

        self.setLayout(layout)
    
    def get_data(self):
        return {
            'article_id': self.article_combo.currentData(),
            'quantite': self.quantite_spinbox.value(),
            'demandeur': self.demandeur_input.text(),
            'date_demande': self.date_demande.date().toString('yyyy-MM-dd'),
            'notes': self.notes_input.toPlainText()
        }
