from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox, QDialog, QLabel, QLineEdit,
    QComboBox, QSpinBox, QTextEdit, QDateEdit, QFormLayout, QHeaderView
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QFont, QColor
from datetime import datetime
from src.utils.localization import translator
from src.utils.sound_service import SoundService

class StockMovementsWidget(QWidget):
    stock_updated = pyqtSignal()  # Signal to notify when stock is updated
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.sound_service = SoundService()
        self.init_ui()
        self.load_movements()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("حركات المخزون - Stock Movements")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.btn_entree = QPushButton("➕ إدخال - Entrée")
        self.btn_entree.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        self.btn_entree.clicked.connect(lambda: self.add_movement('ENTREE'))
        
        self.btn_sortie = QPushButton("➖ إخراج - Sortie")
        self.btn_sortie.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.btn_sortie.clicked.connect(lambda: self.add_movement('SORTIE'))
        
        self.btn_refresh = QPushButton("🔄 تحديث - Actualiser")
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.btn_refresh.clicked.connect(self.load_movements)
        
        button_layout.addWidget(self.btn_entree)
        button_layout.addWidget(self.btn_sortie)
        button_layout.addWidget(self.btn_refresh)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'التاريخ\nDate',
            'النوع\nType',
            'المقال\nArticle',
            'الكمية\nQuantité',
            'المورد\nFournisseur',
            'المستخدم\nUtilisateur',
            'الطالب\nDemandeur',
            'طلب الخدمة\nDemande Service',
            'السبب\nMotif',
            'ملاحظات\nRemarques'
        ])
        
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 2px solid #ddd;
                border-radius: 8px;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 10px;
                font-size: 13px;
            }
            QTableWidget::item:selected {
                background-color: #6366f1;
                color: white;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Article column
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)  # Motif column
        self.table.horizontalHeader().setSectionResizeMode(8, QHeaderView.ResizeMode.Stretch)  # Remarques column
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setRowHeight(0, 50)
        self.table.verticalHeader().setDefaultSectionSize(50)
        
        layout.addWidget(self.table)
        self.setLayout(layout)
    
    def load_movements(self):
        """Load all stock movements"""
        self.table.setRowCount(0)

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT sm.id, sm.date, sm.type, sm.quantite, sm.motif, sm.remarques,
                   sm.demandeur, sm.demande_service_id, 
                   COALESCE(sm.fournisseur_nom, f.nom) as fournisseur_nom,
                   a.nom as article_nom, u.username, ds.titre as demande_service_titre
            FROM mouvements_stock sm
            LEFT JOIN articles a ON sm.article_id = a.id
            LEFT JOIN users u ON sm.user_id = u.id
            LEFT JOIN demandes_service ds ON sm.demande_service_id = ds.id
            LEFT JOIN fournisseurs f ON sm.fournisseur_id = f.id
            ORDER BY sm.date DESC
        ''')

        movements = cursor.fetchall()
        conn.close()

        for movement in movements:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Date
            self.table.setItem(row, 0, QTableWidgetItem(movement['date']))

            # Type with color and emoji
            if movement['type'] == 'ENTREE':
                type_text = "⬆️ إدخال\nENTRÉE"
                type_item = QTableWidgetItem(type_text)
                type_item.setBackground(QColor('#27ae60'))  # Green
                type_item.setForeground(Qt.GlobalColor.white)
            else:
                type_text = "⬇️ إخراج\nSORTIE"
                type_item = QTableWidgetItem(type_text)
                type_item.setBackground(QColor('#e74c3c'))  # Red
                type_item.setForeground(Qt.GlobalColor.white)
            
            type_item.setTextAlignment(Qt.AlignCenter)
            font = type_item.font()
            font.setBold(True)
            font.setPointSize(11)
            type_item.setFont(font)
            self.table.setItem(row, 1, type_item)

            # Article
            self.table.setItem(row, 2, QTableWidgetItem(movement['article_nom'] or 'N/A'))

            # Quantity
            qty_item = QTableWidgetItem(str(movement['quantite']))
            qty_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 3, qty_item)

            # Fournisseur
            self.table.setItem(row, 4, QTableWidgetItem(movement['fournisseur_nom'] or '-'))

            # User
            self.table.setItem(row, 5, QTableWidgetItem(movement['username'] or 'N/A'))

            # Demandeur
            self.table.setItem(row, 6, QTableWidgetItem(movement['demandeur'] or ''))

            # Demande Service
            demande_service_text = ''
            if movement['demande_service_id'] and movement['demande_service_titre']:
                demande_service_text = f"#{movement['demande_service_id']} - {movement['demande_service_titre']}"
            self.table.setItem(row, 7, QTableWidgetItem(demande_service_text))

            # Motif
            self.table.setItem(row, 8, QTableWidgetItem(movement['motif'] or ''))

            # Remarques
            self.table.setItem(row, 9, QTableWidgetItem(movement['remarques'] or ''))
    
    def add_movement(self, movement_type):
        """Add new stock movement"""
        dialog = StockMovementDialog(self.db, movement_type, self)
        if dialog.exec():
            self.load_movements()
            self.stock_updated.emit()  # Emit signal to update articles table


class StockMovementDialog(QDialog):
    def __init__(self, db, movement_type, parent=None):
        super().__init__(parent)
        self.db = db
        self.movement_type = movement_type
        self.setWindowTitle(f"{'إدخال - Entrée' if movement_type == 'ENTREE' else 'إخراج - Sortie'}")
        self.setMinimumWidth(500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()
        
        # Date
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setStyleSheet("""
            QDateEdit {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        form.addRow("التاريخ - Date:", self.date_input)
        
        # Article selection
        self.article_combo = QComboBox()
        self.load_articles()
        self.article_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        form.addRow("المقال - Article:", self.article_combo)
        
        # Quantity
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 999999)
        self.quantity_input.setStyleSheet("""
            QSpinBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        form.addRow("الكمية - Quantité:", self.quantity_input)
        
        # Fournisseur (for ENTREE)
        self.fournisseur_combo = QComboBox()
        self.fournisseur_combo.addItem("-- بدون مورد / Sans fournisseur --", None)
        if self.movement_type == 'ENTREE':
            self.load_suppliers()
        self.fournisseur_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        if self.movement_type == 'ENTREE':
            form.addRow("المورد - Fournisseur:", self.fournisseur_combo)
        
        # Demandeur (for both ENTREE and SORTIE)
        self.demandeur_combo = QComboBox()
        self.demandeur_combo.setEditable(True)
        self.load_users()
        self.demandeur_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        form.addRow("الطالب - Demandeur:", self.demandeur_combo)
        
        # Service Request (for SORTIE only)
        self.service_request_combo = QComboBox()
        self.service_request_combo.addItem("-- بدون طلب خدمة / Sans demande --", None)
        if self.movement_type == 'SORTIE':
            self.load_service_requests()
        self.service_request_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        if self.movement_type == 'SORTIE':
            form.addRow("طلب الخدمة - Demande Service:", self.service_request_combo)
        
        # Motif
        self.motif_input = QLineEdit()
        self.motif_input.setPlaceholderText("السبب - Motif...")
        self.motif_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        form.addRow("السبب - Motif:", self.motif_input)
        
        # Remarques
        self.remarques_input = QTextEdit()
        self.remarques_input.setPlaceholderText("ملاحظات - Remarques...")
        self.remarques_input.setMaximumHeight(100)
        self.remarques_input.setStyleSheet("""
            QTextEdit {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
            }
        """)
        form.addRow("ملاحظات - Remarques:", self.remarques_input)
        
        layout.addLayout(form)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("💾 حفظ - Enregistrer")
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        self.btn_save.clicked.connect(self.save_movement)
        
        self.btn_cancel = QPushButton("❌ إلغاء - Annuler")
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.btn_cancel.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.btn_save)
        button_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_articles(self):
        """Load articles into combo box"""
        articles = self.db.get_articles()
        for article in articles:
            self.article_combo.addItem(
                f"{article['nom']} ({article['code']}) - Stock: {article['stock_actuel']}",
                article['id']
            )
    
    def load_suppliers(self):
        """Load suppliers into combo box"""
        suppliers = self.db.get_fournisseurs()
        for supplier in suppliers:
            self.fournisseur_combo.addItem(supplier['nom'], supplier['id'])
    
    def load_users(self):
        """Load users for demandeur selection"""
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
            
            # Track added names to avoid duplicates
            added_names = set()
            
            # Add current user first if available
            if current_user_name and current_user_name not in added_names:
                self.demandeur_combo.addItem(current_user_name, current_user_name)
                added_names.add(current_user_name)
            
            for user in users:
                display_name = user['full_name'] if user['full_name'] else user['username']
                # Don't add duplicates
                if display_name not in added_names:
                    self.demandeur_combo.addItem(display_name, display_name)
                    added_names.add(display_name)
        except Exception as e:
            print(f"Error loading users: {e}")
    
    def load_service_requests(self):
        """Load open service requests"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, titre, demandeur, priorite
                FROM demandes_service
                WHERE statut != 'Résolu'
                ORDER BY date_demande DESC
                LIMIT 50
            ''')
            requests = cursor.fetchall()
            conn.close()
            
            for req in requests:
                label = f"#{req['id']} - {req['titre']} ({req['demandeur']}) - {req['priorite']}"
                self.service_request_combo.addItem(label, req['id'])
        except Exception as e:
            print(f"Error loading service requests: {e}")
    
    def save_movement(self):
        """Save stock movement"""
        if self.article_combo.currentIndex() < 0:
            QMessageBox.warning(self, "تحذير - Attention", "الرجاء اختيار مقال - Veuillez sélectionner un article")
            return

        article_id = self.article_combo.currentData()
        quantity = self.quantity_input.value()

        # Check stock for SORTIE
        if self.movement_type == 'SORTIE':
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT stock_actuel FROM articles WHERE id = ?', (article_id,))
            result = cursor.fetchone()
            conn.close()

            if result and result['stock_actuel'] < quantity:
                # تشغيل صوت تحذير
                if hasattr(self.parent(), 'sound_service'):
                    self.parent().sound_service.play_warning()
                
                QMessageBox.warning(
                    self,
                    "تحذير - Attention",
                    f"المخزون غير كافي - Stock insuffisant!\nالمخزون الحالي - Stock actuel: {result['stock_actuel']}"
                )
                return

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()

            # Prepare additional fields
            demandeur = None
            demande_service_id = None
            fournisseur_id = None
            fournisseur_nom = None
            
            # Get demandeur from combo (either selected or typed)
            demandeur_text = self.demandeur_combo.currentText().strip()
            if demandeur_text:
                demandeur = demandeur_text
            
            # Get fournisseur for ENTREE
            if self.movement_type == 'ENTREE' and self.fournisseur_combo.currentData():
                fournisseur_id = self.fournisseur_combo.currentData()
                fournisseur_nom = self.fournisseur_combo.currentText()
            
            if self.movement_type == 'SORTIE':
                if self.service_request_combo.currentData():
                    demande_service_id = self.service_request_combo.currentData()

            # Add movement
            cursor.execute('''
                INSERT INTO mouvements_stock (date, type, article_id, quantite, motif, remarques, user_id, demandeur, demande_service_id, fournisseur_id, fournisseur_nom)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.date_input.date().toString('yyyy-MM-dd'),
                self.movement_type,
                article_id,
                quantity,
                self.motif_input.text(),
                self.remarques_input.toPlainText(),
                1,  # user_id
                demandeur,
                demande_service_id,
                fournisseur_id,
                fournisseur_nom
            ))

            # Update stock
            if self.movement_type == 'ENTREE':
                cursor.execute('''
                    UPDATE articles
                    SET stock_actuel = stock_actuel + ?
                    WHERE id = ?
                ''', (quantity, article_id))
            else:  # SORTIE
                cursor.execute('''
                    UPDATE articles
                    SET stock_actuel = stock_actuel - ?
                    WHERE id = ?
                ''', (quantity, article_id))

            conn.commit()
            conn.close()

            # تشغيل صوت النجاح
            if hasattr(self.parent(), 'sound_service'):
                self.parent().sound_service.play_success()
            
            QMessageBox.information(self, "نجاح - Succès", "تم حفظ الحركة بنجاح - Mouvement enregistré avec succès")
            self.accept()

        except Exception as e:
            QMessageBox.critical(self, "خطأ - Erreur", f"خطأ في الحفظ - Erreur lors de l'enregistrement:\n{str(e)}")
