from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QTextEdit, QFormLayout, QMessageBox, QComboBox,
    QDateEdit, QSpinBox, QFrame, QGroupBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.utils.localization import translator
from src.ui.theme import get_table_style
from src.utils.sound_service import SoundService

class ServiceRequestsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.sound_service = SoundService()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        header_layout = QHBoxLayout()

        title = QLabel("🔧 " + translator.translate('service_requests'))
        title.setFont(QFont('Segoe UI', 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #6366f1; margin-bottom: 10px;")
        header_layout.addWidget(title)

        header_layout.addStretch()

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
            QPushButton:pressed {
                background-color: #047857;
            }
        """)
        self.add_btn.clicked.connect(self.add_request)
        actions_layout.addWidget(self.add_btn)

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
            QPushButton:pressed {
                background-color: #4338ca;
            }
        """)
        self.edit_btn.clicked.connect(self.edit_request)
        actions_layout.addWidget(self.edit_btn)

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
            QPushButton:pressed {
                background-color: #b91c1c;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_request)
        actions_layout.addWidget(self.delete_btn)

        self.resolve_btn = QPushButton("✅ Resolve")
        self.resolve_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.resolve_btn.setMinimumSize(120, 40)
        self.resolve_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d97706;
            }
            QPushButton:pressed {
                background-color: #b45309;
            }
        """)
        self.resolve_btn.clicked.connect(self.resolve_request)
        actions_layout.addWidget(self.resolve_btn)

        header_layout.addWidget(actions_group)
        layout.addLayout(header_layout)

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
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            'ID',
            translator.translate('title'),
            translator.translate('description'),
            translator.translate('requester'),
            'Fournisseur',
            translator.translate('priority'),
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
            SELECT *
            FROM demandes_service
            ORDER BY date_demande DESC
        ''')
        requests = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(len(requests))
        for row, request in enumerate(requests):
            self.table.setItem(row, 0, QTableWidgetItem(str(request['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(request['titre'])))
            desc = request['description'][:50] if request['description'] else '-'
            self.table.setItem(row, 2, QTableWidgetItem(str(desc)))
            self.table.setItem(row, 3, QTableWidgetItem(str(request['demandeur'] or '-')))
            self.table.setItem(row, 4, QTableWidgetItem(str(request['fournisseur_nom'] or '-')))
            self.table.setItem(row, 5, QTableWidgetItem(str(request['priorite'])))
            self.table.setItem(row, 6, QTableWidgetItem(str(request['date_demande'])[:10]))
            self.table.setItem(row, 7, QTableWidgetItem(str(request['statut'])))
            notes = request['notes'] if request['notes'] else '-'
            self.table.setItem(row, 8, QTableWidgetItem(str(notes)))
        
        self.table.resizeColumnsToContents()
    
    def add_request(self):
        dialog = ServiceRequestDialog(self.db)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO demandes_service (titre, description, demandeur, fournisseur_id, fournisseur_nom, priorite, notes, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'En attente')
            ''', (data['titre'], data['description'], data['demandeur'], data['fournisseur_id'], data['fournisseur_nom'], data['priorite'], data['notes']))
            conn.commit()
            conn.close()
            
            self.sound_service.play_success()
            QMessageBox.information(self, translator.translate('save'), 'Service request created successfully!')
            self.load_data()
    
    def edit_request(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a service request!')
            return
        
        QMessageBox.information(self, 'Edit', 'Edit functionality to be implemented!')
    
    def delete_request(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a service request!')
            return
        
        if QMessageBox.question(self, 'Confirm', 'Delete this service request?') == QMessageBox.StandardButton.Yes:
            row = self.table.row(selected[0])
            request_id = int(self.table.item(row, 0).text())
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM demandes_service WHERE id = ?', (request_id,))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, 'Delete', 'Service request deleted successfully!')
            self.load_data()
    
    def resolve_request(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select a service request!')
            return
        
        row = self.table.row(selected[0])
        request_id = int(self.table.item(row, 0).text())
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE demandes_service SET statut = ?, date_resolution = datetime("now") WHERE id = ?', ('Résolue', request_id))
        conn.commit()
        conn.close()
        
        QMessageBox.information(self, 'Success', 'Service request resolved!')
        self.load_data()
    
    def refresh_ui(self):
        # Update button texts
        self.add_btn.setText("➕ " + translator.translate('add'))
        self.edit_btn.setText("✏️ " + translator.translate('edit'))
        self.delete_btn.setText("🗑️ " + translator.translate('delete'))
        
        # Reload data
        self.load_data()

class ServiceRequestDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(translator.translate('add') + ' ' + translator.translate('service_requests'))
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

        title = QLabel(self.windowTitle())
        title.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)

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

        self.titre_input = QLineEdit()
        self.titre_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #6366f1;
            }
        """)
        form_layout.addRow(translator.translate('title') + ':', self.titre_input)

        self.description_input = QTextEdit()
        self.description_input.setMinimumHeight(80)
        self.description_input.setStyleSheet("""
            QTextEdit {
                padding: 10px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QTextEdit:focus {
                border-color: #6366f1;
            }
        """)
        form_layout.addRow(translator.translate('description') + ':', self.description_input)

        self.demandeur_combo = QComboBox()
        self.demandeur_combo.setEditable(True)
        
        # Load users from database
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, username, full_name
                FROM users
                WHERE actif = 1
                ORDER BY username
            ''')
            users = cursor.fetchall()
            conn.close()
            
            # Get current user name from database
            current_user_name = ""
            if hasattr(self.db, 'current_user') and self.db.current_user:
                current_user_name = self.db.current_user.get('full_name') or self.db.current_user.get('username') or ""
            
            # Add current user first if available
            if current_user_name:
                self.demandeur_combo.addItem(current_user_name)
            
            for user in users:
                display_name = user['full_name'] if user['full_name'] else user['username']
                # Don't add current user again
                if display_name != current_user_name:
                    self.demandeur_combo.addItem(display_name)
        except Exception as e:
            print(f"Error loading users: {e}")
        
        self.demandeur_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
                min-width: 120px;
            }
            QComboBox:focus {
                border-color: #6366f1;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
        """)
        form_layout.addRow(translator.translate('requester') + ':', self.demandeur_combo)

        # Fournisseur
        self.fournisseur_combo = QComboBox()
        self.fournisseur_combo.addItem("-- Sans fournisseur --", None)
        
        # Load suppliers
        suppliers = self.db.get_fournisseurs()
        for supplier in suppliers:
            self.fournisseur_combo.addItem(supplier['nom'], supplier['id'])
        
        self.fournisseur_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
                min-width: 120px;
            }
            QComboBox:focus {
                border-color: #6366f1;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
        """)
        form_layout.addRow('Fournisseur:', self.fournisseur_combo)

        self.priorite_combo = QComboBox()
        self.priorite_combo.addItems(['Basse', 'Normale', 'Haute', 'Urgente'])
        self.priorite_combo.setCurrentText('Normale')
        self.priorite_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
                min-width: 120px;
            }
            QComboBox:focus {
                border-color: #6366f1;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
        """)
        form_layout.addRow(translator.translate('priority') + ':', self.priorite_combo)

        self.notes_input = QTextEdit()
        self.notes_input.setMinimumHeight(60)
        self.notes_input.setStyleSheet("""
            QTextEdit {
                padding: 10px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QTextEdit:focus {
                border-color: #6366f1;
            }
        """)
        form_layout.addRow(translator.translate('notes') + ':', self.notes_input)

        layout.addWidget(form_frame)

        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        save_btn = QPushButton(translator.translate('save'))
        save_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        save_btn.setMinimumWidth(100)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #047857;
            }
        """)
        save_btn.clicked.connect(self.accept)
        buttons_layout.addWidget(save_btn)

        cancel_btn = QPushButton(translator.translate('cancel'))
        cancel_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        cancel_btn.setMinimumWidth(100)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
            QPushButton:pressed {
                background-color: #374151;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)

        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'titre': self.titre_input.text(),
            'description': self.description_input.toPlainText(),
            'demandeur': self.demandeur_combo.currentText(),
            'fournisseur_id': self.fournisseur_combo.currentData(),
            'fournisseur_nom': self.fournisseur_combo.currentText() if self.fournisseur_combo.currentData() else None,
            'priorite': self.priorite_combo.currentText(),
            'notes': self.notes_input.toPlainText()
        }
