from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QTextEdit, QFormLayout, QMessageBox, QSpinBox, QDoubleSpinBox,
    QComboBox, QFrame, QGroupBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon
from src.utils.localization import translator
from src.utils.currency import format_currency
from src.ui.theme import get_table_style
from src.utils.sound_service import SoundService
from PyQt6.QtCore import pyqtSignal

class ArticlesWidget(QWidget):
    low_stock_updated = pyqtSignal()
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.sound_service = SoundService()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header section with title and actions
        header_layout = QHBoxLayout()

        title = QLabel("📦 " + translator.translate('articles'))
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
        self.add_btn.clicked.connect(self.add_article)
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
        self.edit_btn.clicked.connect(self.edit_article)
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
        self.delete_btn.clicked.connect(self.delete_article)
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
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'ID',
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
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setStyleSheet(get_table_style())
        table_layout.addWidget(self.table)
        
        # إضافة إجمالي القيمة
        self.total_label = QLabel()
        self.total_label.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        self.total_label.setStyleSheet("""
            QLabel {
                background-color: #f8f9fa;
                color: #2c3e50;
                padding: 10px;
                border: 2px solid #6366f1;
                border-radius: 8px;
                margin-top: 10px;
            }
        """)
        self.total_label.setAlignment(Qt.AlignCenter)
        table_layout.addWidget(self.total_label)

        layout.addWidget(table_frame)

        self.setLayout(layout)
        self.load_data()
    
    def load_data(self):
        articles = self.db.get_articles()
        total_value = 0
        low_stock_count = 0
        
        self.table.setRowCount(len(articles))
        for row, article in enumerate(articles):
            try:
                prix_unitaire = float(article['prix_unitaire'] or 0)
            except Exception:
                prix_unitaire = 0.0
            try:
                stock_actuel = float(article['stock_actuel'] or 0)
            except Exception:
                stock_actuel = 0.0
            prix_total = prix_unitaire * stock_actuel
            total_value += prix_total
            
            # تحقق من المخزون المنخفض
            if stock_actuel <= article['stock_min']:
                low_stock_count += 1
            
            self.table.setItem(row, 0, QTableWidgetItem(str(article['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(article['code'])))
            self.table.setItem(row, 2, QTableWidgetItem(str(article['nom'])))
            self.table.setItem(row, 3, QTableWidgetItem(str(article['unite'] or 'Pièce')))
            self.table.setItem(row, 4, QTableWidgetItem(str(stock_actuel)))
            self.table.setItem(row, 5, QTableWidgetItem(str(article['stock_min'])))
            self.table.setItem(row, 6, QTableWidgetItem(str(article['stock_max'])))
            item_unit = QTableWidgetItem(format_currency(prix_unitaire))
            item_unit.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 7, item_unit)

            item_total = QTableWidgetItem(format_currency(prix_total))
            item_total.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 8, item_total)
            fournisseur = article['fournisseur_nom'] if article['fournisseur_nom'] else '-'
            self.table.setItem(row, 9, QTableWidgetItem(fournisseur))
        
        # تحديث إجمالي القيمة
        self.total_label.setText(f"💰 إجمالي قيمة المخزون | Total Inventory Value: {format_currency(total_value)}")
        
        # تشغيل تنبيه صوتي للمخزون المنخفض وإرسال إشارة
        if low_stock_count > 0:
            self.sound_service.play_low_stock_alert()
        
        self.low_stock_updated.emit()
        self.table.resizeColumnsToContents()
    
    def add_article(self):
        dialog = ArticleDialog(self.db)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            result = self.db.add_article(
                data['nom'],
                data['code'],
                data['unite'],
                data['stock_min'],
                data['stock_max'],
                data['prix_unitaire'],
                data['fournisseur_id'],
                data['description']
            )
            if result:
                self.sound_service.play_success()
                QMessageBox.information(self, translator.translate('save'), '✅ Article added successfully!\nتم إضافة المادة بنجاح!')
                self.load_data()
            else:
                self.sound_service.play_warning()
                QMessageBox.warning(self, '⚠️ Error - خطأ', '❌ Article code or name already exists!\nالكود أو اسم المادة موجود بالفعل!')
    
    def edit_article(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select an article!')
            return

        row = self.table.row(selected[0])
        article_id = int(self.table.item(row, 0).text())
        code = self.table.item(row, 1).text()
        nom = self.table.item(row, 2).text()
        unite = self.table.item(row, 3).text()
        stock_actuel = int(self.table.item(row, 4).text())
        stock_min = int(self.table.item(row, 5).text())
        stock_max = int(self.table.item(row, 6).text())
        prix_unitaire = float(self.table.item(row, 7).text().replace(' DZD', ''))
        fournisseur_nom = self.table.item(row, 9).text()

        # Get fournisseur_id from name
        fournisseur_id = None
        if fournisseur_nom != '-':
            suppliers = self.db.get_fournisseurs()
            for supplier in suppliers:
                if supplier['nom'] == fournisseur_nom:
                    fournisseur_id = supplier['id']
                    break

        # Get description from database
        articles = self.db.get_articles()
        description = ''
        for article in articles:
            if article['id'] == article_id:
                description = article['description'] or ''
                break

        dialog = ArticleDialog(self.db, article_id=article_id, code=code, nom=nom, unite=unite,
                              stock_min=stock_min, stock_max=stock_max, prix_unitaire=prix_unitaire,
                              fournisseur_id=fournisseur_id, description=description)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            result = self.db.update_article(
                article_id,
                data['nom'],
                data['code'],
                data['unite'],
                data['stock_min'],
                data['stock_max'],
                data['prix_unitaire'],
                data['fournisseur_id'],
                data['description']
            )
            if result:
                self.sound_service.play_success()
                QMessageBox.information(self, translator.translate('save'), '✅ Article updated successfully!\nتم تحديث المادة بنجاح!')
                self.load_data()
            else:
                self.sound_service.play_warning()
                QMessageBox.warning(self, '⚠️ Error - خطأ', '❌ Article code or name already exists!\nالكود أو اسم المادة موجود بالفعل!')
    
    def delete_article(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Warning', 'Please select an article!')
            return

        row = self.table.row(selected[0])
        article_id = int(self.table.item(row, 0).text())

        if QMessageBox.question(self, 'Confirm', 'Delete this article?') == QMessageBox.StandardButton.Yes:
            result = self.db.delete_article(article_id)
            if result:
                QMessageBox.information(self, 'Success', 'Article deleted successfully!')
                self.load_data()
            else:
                QMessageBox.warning(self, 'Error', 'Failed to delete article!')
    
    def refresh_ui(self):
        # Update button texts
        self.add_btn.setText("➕ " + translator.translate('add'))
        self.edit_btn.setText("✏️ " + translator.translate('edit'))
        self.delete_btn.setText("🗑️ " + translator.translate('delete'))
        
        # Update table headers
        headers = [
            'ID',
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
        self.table.setHorizontalHeaderLabels(headers)
        
        # Reload data
        self.load_data()

class ArticleDialog(QDialog):
    def __init__(self, db, article_id=None, code='', nom='', unite='', stock_min=10, stock_max=100, prix_unitaire=0.0, fournisseur_id=None, description=''):
        super().__init__()
        self.db = db
        self.article_id = article_id
        self.init_ui()

        if article_id:
            self.code_input.setText(code)
            self.nom_input.setText(nom)
            self.unite_combo.setCurrentText(unite)
            self.stock_min_spinbox.setValue(stock_min)
            self.stock_max_spinbox.setValue(stock_max)
            self.prix_spinbox.setValue(prix_unitaire)
            if fournisseur_id:
                index = self.fournisseur_combo.findData(fournisseur_id)
                if index >= 0:
                    self.fournisseur_combo.setCurrentIndex(index)
            self.description_input.setPlainText(description)
    
    def init_ui(self):
        if self.article_id:
            self.setWindowTitle(translator.translate('edit') + ' ' + translator.translate('articles'))
        else:
            self.setWindowTitle(translator.translate('add') + ' ' + translator.translate('articles'))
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
        self.code_input = QLineEdit()
        self.code_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('code') + ':', self.code_input)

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

        self.unite_combo = QComboBox()
        self.unite_combo.addItems(['Pièce', 'Kg', 'Mètre', 'Litre', 'Boîte', 'Paquet'])
        self.unite_combo.setStyleSheet("""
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
            QComboBox::down-arrow {
                image: url(down_arrow.png);
                width: 12px;
                height: 12px;
            }
        """)
        form_layout.addRow(translator.translate('unit') + ':', self.unite_combo)

        self.stock_min_spinbox = QSpinBox()
        self.stock_min_spinbox.setValue(10)
        self.stock_min_spinbox.setStyleSheet("""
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
        form_layout.addRow(translator.translate('min_stock') + ':', self.stock_min_spinbox)

        self.stock_max_spinbox = QSpinBox()
        self.stock_max_spinbox.setValue(100)
        self.stock_max_spinbox.setStyleSheet("""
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
        form_layout.addRow(translator.translate('max_stock') + ':', self.stock_max_spinbox)

        self.prix_spinbox = QDoubleSpinBox()
        self.prix_spinbox.setDecimals(2)
        self.prix_spinbox.setRange(0, 999999999.99)
        self.prix_spinbox.setStyleSheet("""
            QDoubleSpinBox {
                padding: 8px;
                border: 2px solid #e1e8ed;
                border-radius: 8px;
                font-size: 12px;
                background-color: white;
            }
            QDoubleSpinBox:focus {
                border-color: #3498db;
            }
        """)
        form_layout.addRow(translator.translate('unit_price') + ':', self.prix_spinbox)

        self.fournisseur_combo = QComboBox()
        suppliers = self.db.get_fournisseurs()
        self.fournisseur_combo.addItem('-', None)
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
                border-color: #3498db;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
        """)
        form_layout.addRow(translator.translate('supplier') + ':', self.fournisseur_combo)

        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)
        self.description_input.setStyleSheet("""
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
        form_layout.addRow(translator.translate('description') + ':', self.description_input)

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
        save_btn.clicked.connect(self.validate_and_accept)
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
    
    def validate_and_accept(self):
        """التحقق من صحة البيانات قبل الحفظ"""
        # التحقق من الحقول المطلوبة
        if not self.code_input.text().strip():
            QMessageBox.warning(self, 'تحذير - Warning', 'الرجاء إدخال كود المادة\nPlease enter article code')
            self.code_input.setFocus()
            return
        
        if not self.nom_input.text().strip():
            QMessageBox.warning(self, 'تحذير - Warning', 'الرجاء إدخال اسم المادة\nPlease enter article name')
            self.nom_input.setFocus()
            return
        
        # التحقق من أن الحد الأدنى أقل من الحد الأقصى
        if self.stock_min_spinbox.value() >= self.stock_max_spinbox.value():
            QMessageBox.warning(self, 'تحذير - Warning', 'الحد الأدنى يجب أن يكون أقل من الحد الأقصى\nMinimum stock must be less than maximum stock')
            self.stock_min_spinbox.setFocus()
            return
        
        # إذا كانت البيانات صحيحة، قبول الحوار
        self.accept()
    
    def get_data(self):
        return {
            'code': self.code_input.text(),
            'nom': self.nom_input.text(),
            'unite': self.unite_combo.currentText(),
            'stock_min': self.stock_min_spinbox.value(),
            'stock_max': self.stock_max_spinbox.value(),
            'prix_unitaire': self.prix_spinbox.value(),
            'fournisseur_id': self.fournisseur_combo.currentData(),
            'description': self.description_input.toPlainText()
        }
