from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QTextEdit, QFormLayout, QMessageBox, QFrame, QGroupBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from src.utils.localization import translator

class SuppliersWidget(QWidget):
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

        title = QLabel("🏭 " + translator.translate('suppliers'))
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
        self.add_btn.clicked.connect(self.add_supplier)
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
        self.edit_btn.clicked.connect(self.edit_supplier)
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
        self.delete_btn.clicked.connect(self.delete_supplier)
        actions_layout.addWidget(self.delete_btn)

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
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            'ID',
            translator.translate('name'),
            translator.translate('address'),
            translator.translate('phone'),
            translator.translate('email'),
            translator.translate('contact_person')
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)  # Enable column sorting
        self.table.verticalHeader().setDefaultSectionSize(50)
        
        # Apply modern table styles from theme
        from src.ui.theme import get_table_style
        self.table.setStyleSheet(get_table_style())
        table_layout.addWidget(self.table)

        layout.addWidget(table_frame)

        self.setLayout(layout)
        self.load_data()
    
    def load_data(self):
        suppliers = self.db.get_fournisseurs()
        
        self.table.setRowCount(len(suppliers))
        for row, supplier in enumerate(suppliers):
            self.table.setItem(row, 0, QTableWidgetItem(str(supplier['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(supplier['nom'])))
            self.table.setItem(row, 2, QTableWidgetItem(str(supplier['adresse'] or '')))
            self.table.setItem(row, 3, QTableWidgetItem(str(supplier['telephone'] or '')))
            self.table.setItem(row, 4, QTableWidgetItem(str(supplier['email'] or '')))
            self.table.setItem(row, 5, QTableWidgetItem(str(supplier['contact_person'] or '')))
        
        self.table.resizeColumnsToContents()
    
    def add_supplier(self):
        dialog = SupplierDialog()
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            result = self.db.add_fournisseur(
                data['nom'],
                data['adresse'],
                data['telephone'],
                data['email'],
                data['contact_person']
            )
            if result:
                QMessageBox.information(self, translator.translate('save'), 'Supplier added successfully!')
                self.load_data()
            else:
                QMessageBox.warning(self, 'Error', 'Supplier name already exists!')
    
    def edit_supplier(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a supplier!')
            return
        
        row = self.table.row(selected[0])
        supplier_id = int(self.table.item(row, 0).text())
        nom = self.table.item(row, 1).text()
        adresse = self.table.item(row, 2).text()
        telephone = self.table.item(row, 3).text()
        email = self.table.item(row, 4).text()
        contact_person = self.table.item(row, 5).text()
        
        dialog = SupplierDialog(supplier_id=supplier_id, nom=nom, adresse=adresse, 
                               telephone=telephone, email=email, contact_person=contact_person)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self.db.update_supplier(
                supplier_id,
                data['nom'],
                data['adresse'],
                data['telephone'],
                data['email'],
                data['contact_person']
            )
            QMessageBox.information(self, 'Success', 'Supplier updated successfully!')
            self.load_data()
    
    def delete_supplier(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a supplier!')
            return
        
        row = self.table.row(selected[0])
        supplier_id = int(self.table.item(row, 0).text())
        
        if QMessageBox.question(self, 'Confirm', 'Delete this supplier?') == QMessageBox.StandardButton.Yes:
            self.db.delete_supplier(supplier_id)
            QMessageBox.information(self, 'Success', 'Supplier deleted successfully!')
            self.load_data()
    
    def refresh_ui(self):
        # Update button texts
        self.add_btn.setText("➕ " + translator.translate('add'))
        self.edit_btn.setText("✏️ " + translator.translate('edit'))
        self.delete_btn.setText("🗑️ " + translator.translate('delete'))
        
        # Reload data
        self.load_data()

class SupplierDialog(QDialog):
    def __init__(self, supplier_id=None, nom='', adresse='', telephone='', email='', contact_person=''):
        super().__init__()
        self.supplier_id = supplier_id
        self.init_ui()
        
        if supplier_id:
            self.nom_input.setText(nom)
            self.adresse_input.setText(adresse)
            self.telephone_input.setText(telephone)
            self.email_input.setText(email)
            self.contact_input.setText(contact_person)
    
    def init_ui(self):
        if self.supplier_id:
            self.setWindowTitle(translator.translate('edit') + ' ' + translator.translate('suppliers'))
        else:
            self.setWindowTitle(translator.translate('add') + ' ' + translator.translate('suppliers'))
        self.setGeometry(100, 100, 500, 450)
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
        self.nom_input = QLineEdit()
        self.nom_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('name') + ':', self.nom_input)

        self.adresse_input = QLineEdit()
        self.adresse_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('address') + ':', self.adresse_input)

        self.telephone_input = QLineEdit()
        self.telephone_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('phone') + ':', self.telephone_input)

        self.email_input = QLineEdit()
        self.email_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('email') + ':', self.email_input)

        self.contact_input = QLineEdit()
        self.contact_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('contact_person') + ':', self.contact_input)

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
            'nom': self.nom_input.text(),
            'adresse': self.adresse_input.text(),
            'telephone': self.telephone_input.text(),
            'email': self.email_input.text(),
            'contact_person': self.contact_input.text()
        }
