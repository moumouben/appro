from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QLineEdit, QDialog, QFormLayout,
    QMessageBox, QComboBox, QDateEdit, QDoubleSpinBox, QTextEdit,
    QSpinBox, QGroupBox, QListWidget
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.database.db import Database
from src.utils.localization import translator
from datetime import datetime

class TiresWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.title = QLabel()
        self.title.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        layout.addWidget(self.title)
        
        btn_layout = QHBoxLayout()
        
        self.add_btn = QPushButton()
        self.add_btn.setObjectName("addBtn")
        self.add_btn.clicked.connect(self.add_tire)
        btn_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton()
        self.edit_btn.setObjectName("editBtn")
        self.edit_btn.clicked.connect(self.edit_tire)
        btn_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton()
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.delete_tire)
        btn_layout.addWidget(self.delete_btn)
        
        self.mount_btn = QPushButton()
        self.mount_btn.setObjectName("editBtn")
        self.mount_btn.clicked.connect(self.mount_tire)
        btn_layout.addWidget(self.mount_btn)
        
        self.inspect_btn = QPushButton()
        self.inspect_btn.setObjectName("refreshBtn")
        self.inspect_btn.clicked.connect(self.inspect_tire)
        btn_layout.addWidget(self.inspect_btn)
        
        self.refresh_btn = QPushButton()
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(self.refresh_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        filter_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self.filter_data)
        filter_layout.addWidget(self.search_input)
        
        self.status_label = QLabel()
        filter_layout.addWidget(self.status_label)
        self.status_filter = QComboBox()
        self.status_filter.currentIndexChanged.connect(self.filter_data)
        filter_layout.addWidget(self.status_filter)
        
        layout.addLayout(filter_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.refresh_ui()
    
    def refresh_ui(self):
        lang = translator.get_language_code()
        
        if lang == 'AR':
            self.title.setText("🛞 إدارة الإطارات")
            self.add_btn.setText("➕ إضافة إطار")
            self.edit_btn.setText("✏️ تعديل")
            self.delete_btn.setText("❌ حذف")
            self.mount_btn.setText("🔧 تركيب على حافلة")
            self.inspect_btn.setText("🔍 فحص إطار")
            self.refresh_btn.setText("🔄 تحديث")
            self.search_input.setPlaceholderText("🔍 بحث...")
            self.status_label.setText("الحالة:")
            self.status_filter.clear()
            self.status_filter.addItems(["الكل", "Stock", "Monté", "Usé", "Endommagé"])
            self.table.setHorizontalHeaderLabels([
                "ID", "رقم الإطار", "العلامة", "الموديل", "المقاس", 
                "النوع", "الحالة", "الموقع", "عمق النقش", "DOT", "تاريخ الشراء"
            ])
        elif lang == 'FR':
            self.title.setText("🛞 Gestion des Pneus")
            self.add_btn.setText("➕ Ajouter Pneu")
            self.edit_btn.setText("✏️ Modifier")
            self.delete_btn.setText("❌ Supprimer")
            self.mount_btn.setText("🔧 Monter sur véhicule")
            self.inspect_btn.setText("🔍 Inspecter pneu")
            self.refresh_btn.setText("🔄 Actualiser")
            self.search_input.setPlaceholderText("🔍 Rechercher...")
            self.status_label.setText("Statut:")
            self.status_filter.clear()
            self.status_filter.addItems(["Tous", "Stock", "Monté", "Usé", "Endommagé"])
            self.table.setHorizontalHeaderLabels([
                "ID", "N° Pneu", "Marque", "Modèle", "Dimension", 
                "Type", "Statut", "Position", "Profondeur", "DOT", "Date Achat"
            ])
        else:
            self.title.setText("🛞 Tire Management")
            self.add_btn.setText("➕ Add Tire")
            self.edit_btn.setText("✏️ Edit")
            self.delete_btn.setText("❌ Delete")
            self.mount_btn.setText("🔧 Mount on vehicle")
            self.inspect_btn.setText("🔍 Inspect tire")
            self.refresh_btn.setText("🔄 Refresh")
            self.search_input.setPlaceholderText("🔍 Search...")
            self.status_label.setText("Status:")
            self.status_filter.clear()
            self.status_filter.addItems(["All", "Stock", "Mounted", "Worn", "Damaged"])
            self.table.setHorizontalHeaderLabels([
                "ID", "Tire No", "Brand", "Model", "Size", 
                "Type", "Status", "Position", "Tread Depth", "DOT", "Purchase Date"
            ])
    
    def load_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, numero_pneu, marque, modele, dimension, type_pneu,
                   statut, localisation, profondeur_sculpture, dot, date_achat
            FROM pneumatiques
            ORDER BY numero_pneu
        ''')
        
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                if j == 8 and value:
                    text = f"{float(value):.1f} mm"
                elif j == 10 and value:
                    text = value.split()[0]
                else:
                    text = str(value) if value is not None else ""
                
                item = QTableWidgetItem(text)
                if j == 0:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                
                if j == 6:
                    if value == "Stock":
                        item.setBackground(Qt.GlobalColor.cyan)
                    elif value == "Monté":
                        item.setBackground(Qt.GlobalColor.green)
                    elif value == "Usé":
                        item.setBackground(Qt.GlobalColor.yellow)
                    elif value == "Endommagé":
                        item.setBackground(Qt.GlobalColor.red)
                
                self.table.setItem(i, j, item)
        
        conn.close()
        self.table.resizeColumnsToContents()
    
    def filter_data(self):
        search_text = self.search_input.text().lower()
        status = self.status_filter.currentText()
        
        for i in range(self.table.rowCount()):
            show_row = True
            
            if status != "الكل":
                status_item = self.table.item(i, 6)
                if not status_item or status_item.text() != status:
                    show_row = False
            
            if search_text and show_row:
                match = False
                for j in range(self.table.columnCount()):
                    item = self.table.item(i, j)
                    if item and search_text in item.text().lower():
                        match = True
                        break
                show_row = show_row and match
            
            self.table.setRowHidden(i, not show_row)
    
    def add_tire(self):
        dialog = TireDialog(self.db, self)
        if dialog.exec():
            self.load_data()
    
    def edit_tire(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار إطار للتعديل")
            return
        
        tire_id = int(self.table.item(current_row, 0).text())
        dialog = TireDialog(self.db, self, tire_id)
        if dialog.exec():
            self.load_data()
    
    def delete_tire(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار إطار للحذف")
            return
        
        tire_id = int(self.table.item(current_row, 0).text())
        tire_num = self.table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "تأكيد الحذف",
            f"هل أنت متأكد من حذف الإطار {tire_num}؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE pneumatiques SET actif = 0 WHERE id = ?", (tire_id,))
            conn.commit()
            conn.close()
            self.load_data()
    
    def mount_tire(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار إطار للتركيب")
            return
        
        tire_id = int(self.table.item(current_row, 0).text())
        tire_num = self.table.item(current_row, 1).text()
        status = self.table.item(current_row, 6).text()
        
        if status != "Stock":
            QMessageBox.warning(self, "تحذير", "يجب أن يكون الإطار في المخزن للتركيب")
            return
        
        dialog = TireMountDialog(self.db, self, tire_id, tire_num)
        if dialog.exec():
            self.load_data()
    
    def inspect_tire(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار إطار للفحص")
            return
        
        tire_id = int(self.table.item(current_row, 0).text())
        tire_num = self.table.item(current_row, 1).text()
        
        dialog = TireInspectionDialog(self.db, self, tire_id, tire_num)
        if dialog.exec():
            self.load_data()


class TireDialog(QDialog):
    def __init__(self, db, parent=None, tire_id=None):
        super().__init__(parent)
        self.db = db
        self.tire_id = tire_id
        self.setMinimumWidth(600)
        self.init_ui()
        self.set_window_title()
        
        if tire_id:
            self.load_tire_data()
    
    def set_window_title(self):
        lang = translator.get_language_code()
        if lang == 'AR':
            self.setWindowTitle("إضافة إطار" if self.tire_id is None else "تعديل إطار")
        elif lang == 'FR':
            self.setWindowTitle("Ajouter Pneu" if self.tire_id is None else "Modifier Pneu")
        else:
            self.setWindowTitle("Add Tire" if self.tire_id is None else "Edit Tire")
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.numero_label = QLabel()
        self.numero_input = QLineEdit()
        if self.tire_id is None:
            self.numero_input.setEnabled(False)
        form_layout.addRow(self.numero_label, self.numero_input)
        
        self.marque_label = QLabel()
        self.marque_input = QLineEdit()
        form_layout.addRow(self.marque_label, self.marque_input)
        
        self.modele_label = QLabel()
        self.modele_input = QLineEdit()
        form_layout.addRow(self.modele_label, self.modele_input)
        
        self.dimension_label = QLabel()
        self.dimension_input = QLineEdit()
        form_layout.addRow(self.dimension_label, self.dimension_input)
        
        self.type_label = QLabel()
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "Radial",
            "Diagonal",
            "Tubeless",
            "Tube Type",
            "Rechapé"
        ])
        form_layout.addRow(self.type_label, self.type_combo)
        
        self.dot_label = QLabel()
        self.dot_input = QLineEdit()
        form_layout.addRow(self.dot_label, self.dot_input)
        
        self.date_label = QLabel()
        self.date_achat = QDateEdit()
        self.date_achat.setDate(QDate.currentDate())
        self.date_achat.setCalendarPopup(True)
        form_layout.addRow(self.date_label, self.date_achat)
        
        self.prix_label = QLabel()
        self.prix_input = QDoubleSpinBox()
        self.prix_input.setRange(0, 1000000)
        self.prix_input.setDecimals(2)
        self.prix_input.setSuffix(" DZD")
        form_layout.addRow(self.prix_label, self.prix_input)
        
        self.profondeur_label = QLabel()
        self.profondeur_input = QDoubleSpinBox()
        self.profondeur_input.setRange(0, 30)
        self.profondeur_input.setDecimals(1)
        self.profondeur_input.setSuffix(" mm")
        self.profondeur_input.setValue(15.0)
        form_layout.addRow(self.profondeur_label, self.profondeur_input)
        
        self.statut_label = QLabel()
        self.statut_combo = QComboBox()
        self.statut_combo.addItems(["Stock", "Monté", "Usé", "Endommagé"])
        form_layout.addRow(self.statut_label, self.statut_combo)
        
        self.position_label = QLabel()
        self.position_input = QLineEdit()
        self.position_input.setEnabled(False)
        form_layout.addRow(self.position_label, self.position_input)
        
        self.notes_label = QLabel()
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(60)
        form_layout.addRow(self.notes_label, self.notes_input)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        
        self.save_btn = QPushButton()
        self.save_btn.setObjectName("addBtn")
        self.save_btn.clicked.connect(self.save_tire)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton()
        self.cancel_btn.setObjectName("deleteBtn")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        self.refresh_dialog_ui()
    
    def refresh_dialog_ui(self):
        lang = translator.get_language_code()
        
        if lang == 'AR':
            self.numero_label.setText("رقم الإطار:")
            self.numero_input.setPlaceholderText("تلقائي")
            self.marque_label.setText("العلامة:")
            self.modele_label.setText("الموديل:")
            self.dimension_label.setText("المقاس:")
            self.dimension_input.setPlaceholderText("مثل: 295/80R22.5")
            self.type_label.setText("نوع الإطار:")
            self.dot_label.setText("DOT (سنة الصنع):")
            self.dot_input.setPlaceholderText("مثل: 2023")
            self.date_label.setText("تاريخ الشراء:")
            self.prix_label.setText("السعر:")
            self.profondeur_label.setText("عمق النقش:")
            self.statut_label.setText("الحالة:")
            self.position_label.setText("الموقع:")
            self.position_input.setPlaceholderText("يتم تحديده عند التركيب")
            self.notes_label.setText("ملاحظات:")
            self.save_btn.setText("💾 حفظ")
            self.cancel_btn.setText("❌ إلغاء")
        elif lang == 'FR':
            self.numero_label.setText("N° de pneu:")
            self.numero_input.setPlaceholderText("Automatique")
            self.marque_label.setText("Marque:")
            self.modele_label.setText("Modèle:")
            self.dimension_label.setText("Dimension:")
            self.dimension_input.setPlaceholderText("Ex: 295/80R22.5")
            self.type_label.setText("Type de pneu:")
            self.dot_label.setText("DOT (année de fabrication):")
            self.dot_input.setPlaceholderText("Ex: 2023")
            self.date_label.setText("Date d'achat:")
            self.prix_label.setText("Prix:")
            self.profondeur_label.setText("Profondeur de sculpture:")
            self.statut_label.setText("Statut:")
            self.position_label.setText("Position:")
            self.position_input.setPlaceholderText("Défini lors du montage")
            self.notes_label.setText("Notes:")
            self.save_btn.setText("💾 Enregistrer")
            self.cancel_btn.setText("❌ Annuler")
        else:
            self.numero_label.setText("Tire No:")
            self.numero_input.setPlaceholderText("Automatic")
            self.marque_label.setText("Brand:")
            self.modele_label.setText("Model:")
            self.dimension_label.setText("Size:")
            self.dimension_input.setPlaceholderText("e.g.: 295/80R22.5")
            self.type_label.setText("Tire type:")
            self.dot_label.setText("DOT (year of manufacture):")
            self.dot_input.setPlaceholderText("e.g.: 2023")
            self.date_label.setText("Purchase date:")
            self.prix_label.setText("Price:")
            self.profondeur_label.setText("Tread depth:")
            self.statut_label.setText("Status:")
            self.position_label.setText("Position:")
            self.position_input.setPlaceholderText("Set during mounting")
            self.notes_label.setText("Notes:")
            self.save_btn.setText("💾 Save")
            self.cancel_btn.setText("❌ Cancel")
    
    def load_tire_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT numero_pneu, marque, modele, dimension, type_pneu, dot,
                   date_achat, prix_achat, profondeur_sculpture, statut, 
                   position_actuelle, notes
            FROM pneumatiques
            WHERE id = ?
        ''', (self.tire_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            self.numero_input.setText(str(row[0]))
            self.numero_input.setEnabled(True)
            self.marque_input.setText(str(row[1]) if row[1] else "")
            self.modele_input.setText(str(row[2]) if row[2] else "")
            self.dimension_input.setText(str(row[3]) if row[3] else "")
            self.type_combo.setCurrentText(str(row[4]) if row[4] else "Radial")
            self.dot_input.setText(str(row[5]) if row[5] else "")
            
            if row[6]:
                self.date_achat.setDate(QDate.fromString(row[6].split()[0], "yyyy-MM-dd"))
            
            self.prix_input.setValue(float(row[7]) if row[7] else 0.0)
            self.profondeur_input.setValue(float(row[8]) if row[8] else 15.0)
            self.statut_combo.setCurrentText(str(row[9]) if row[9] else "Stock")
            self.position_input.setText(str(row[10]) if row[10] else "")
            self.position_input.setEnabled(bool(row[10]))
            self.notes_input.setText(str(row[11]) if row[11] else "")
    
    def save_tire(self):
        marque = self.marque_input.text().strip()
        dimension = self.dimension_input.text().strip()
        
        if not marque or not dimension:
            QMessageBox.warning(self, "خطأ", "الرجاء إدخال العلامة والمقاس على الأقل")
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.tire_id is None:
                cursor.execute("SELECT MAX(CAST(SUBSTR(numero_pneu, 4) AS INTEGER)) FROM pneumatiques WHERE numero_pneu LIKE 'PNE%'")
                result = cursor.fetchone()
                next_num = (result[0] or 0) + 1
                numero_pneu = f"PNE{next_num:04d}"
                
                cursor.execute('''
                    INSERT INTO pneumatiques (
                        numero_pneu, marque, modele, dimension, type_pneu, dot,
                        date_achat, prix_achat, profondeur_sculpture, statut,
                        position_actuelle, notes, actif, date_creation
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                ''', (
                    numero_pneu,
                    marque,
                    self.modele_input.text().strip(),
                    dimension,
                    self.type_combo.currentText(),
                    self.dot_input.text().strip(),
                    self.date_achat.date().toString("yyyy-MM-dd"),
                    self.prix_input.value(),
                    self.profondeur_input.value(),
                    self.statut_combo.currentText(),
                    self.position_input.text().strip() or None,
                    self.notes_input.toPlainText().strip(),
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
            else:
                cursor.execute('''
                    UPDATE pneumatiques SET
                        numero_pneu = ?, marque = ?, modele = ?, dimension = ?,
                        type_pneu = ?, dot = ?, date_achat = ?, prix_achat = ?,
                        profondeur_sculpture = ?, statut = ?, notes = ?
                    WHERE id = ?
                ''', (
                    self.numero_input.text().strip(),
                    marque,
                    self.modele_input.text().strip(),
                    dimension,
                    self.type_combo.currentText(),
                    self.dot_input.text().strip(),
                    self.date_achat.date().toString("yyyy-MM-dd"),
                    self.prix_input.value(),
                    self.profondeur_input.value(),
                    self.statut_combo.currentText(),
                    self.notes_input.toPlainText().strip(),
                    self.tire_id
                ))
            
            conn.commit()
            self.accept()
        
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل الحفظ: {str(e)}")
        finally:
            conn.close()


class TireMountDialog(QDialog):
    def __init__(self, db, parent=None, tire_id=None, tire_num=""):
        super().__init__(parent)
        self.db = db
        self.tire_id = tire_id
        self.tire_num = tire_num
        self.setWindowTitle(f"تركيب إطار {tire_num}")
        self.setMinimumWidth(500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        info_label = QLabel(f"<b>الإطار:</b> {self.tire_num}")
        info_label.setFont(QFont('Segoe UI', 12))
        layout.addWidget(info_label)
        
        form_layout = QFormLayout()
        
        self.vehicle_combo = QComboBox()
        self.load_vehicles()
        form_layout.addRow("الحافلة:", self.vehicle_combo)
        
        self.position_combo = QComboBox()
        self.position_combo.addItems([
            "Avant Gauche",
            "Avant Droit",
            "Arrière Gauche 1",
            "Arrière Gauche 2",
            "Arrière Droit 1",
            "Arrière Droit 2",
            "Secours"
        ])
        form_layout.addRow("الموقع:", self.position_combo)
        
        self.kilometrage_input = QSpinBox()
        self.kilometrage_input.setRange(0, 9999999)
        self.kilometrage_input.setSuffix(" km")
        form_layout.addRow("الكيلومتراج:", self.kilometrage_input)
        
        self.date_montage = QDateEdit()
        self.date_montage.setDate(QDate.currentDate())
        self.date_montage.setCalendarPopup(True)
        form_layout.addRow("تاريخ التركيب:", self.date_montage)
        
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(60)
        form_layout.addRow("ملاحظات:", self.notes_input)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        
        mount_btn = QPushButton("🔧 تركيب")
        mount_btn.setObjectName("addBtn")
        mount_btn.clicked.connect(self.mount_tire)
        btn_layout.addWidget(mount_btn)
        
        cancel_btn = QPushButton("❌ إلغاء")
        cancel_btn.setObjectName("deleteBtn")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def load_vehicles(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, numero_parc, immatriculation 
            FROM vehicules 
            WHERE actif = 1 
            ORDER BY numero_parc
        ''')
        
        for row in cursor.fetchall():
            self.vehicle_combo.addItem(f"{row[1]} - {row[2]}", row[0])
        
        conn.close()
    
    def mount_tire(self):
        if self.vehicle_combo.count() == 0:
            QMessageBox.warning(self, "خطأ", "لا توجد حافلات متاحة")
            return
        
        vehicle_id = self.vehicle_combo.currentData()
        position = self.position_combo.currentText()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE pneumatiques 
                SET statut = 'Monté',
                    position_actuelle = ?,
                    vehicule_id = ?
                WHERE id = ?
            ''', (position, vehicle_id, self.tire_id))
            
            cursor.execute('''
                INSERT INTO pneu_montages (
                    pneu_id, vehicule_id, position, date_montage,
                    kilometrage_montage, notes
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                self.tire_id,
                vehicle_id,
                position,
                self.date_montage.date().toString("yyyy-MM-dd"),
                self.kilometrage_input.value(),
                self.notes_input.toPlainText().strip()
            ))
            
            conn.commit()
            QMessageBox.information(self, "نجح", "تم تركيب الإطار بنجاح")
            self.accept()
        
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل التركيب: {str(e)}")
        finally:
            conn.close()


class TireInspectionDialog(QDialog):
    def __init__(self, db, parent=None, tire_id=None, tire_num=""):
        super().__init__(parent)
        self.db = db
        self.tire_id = tire_id
        self.tire_num = tire_num
        self.setWindowTitle(f"فحص إطار {tire_num}")
        self.setMinimumWidth(500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        info_label = QLabel(f"<b>الإطار:</b> {self.tire_num}")
        info_label.setFont(QFont('Segoe UI', 12))
        layout.addWidget(info_label)
        
        form_layout = QFormLayout()
        
        self.date_inspection = QDateEdit()
        self.date_inspection.setDate(QDate.currentDate())
        self.date_inspection.setCalendarPopup(True)
        form_layout.addRow("تاريخ الفحص:", self.date_inspection)
        
        self.profondeur_input = QDoubleSpinBox()
        self.profondeur_input.setRange(0, 30)
        self.profondeur_input.setDecimals(1)
        self.profondeur_input.setSuffix(" mm")
        form_layout.addRow("عمق النقش:", self.profondeur_input)
        
        self.pression_input = QDoubleSpinBox()
        self.pression_input.setRange(0, 15)
        self.pression_input.setDecimals(1)
        self.pression_input.setSuffix(" bar")
        form_layout.addRow("ضغط الهواء:", self.pression_input)
        
        self.etat_combo = QComboBox()
        self.etat_combo.addItems([
            "Excellent",
            "Bon",
            "Moyen",
            "Usé",
            "Critique"
        ])
        self.etat_combo.setCurrentText("Bon")
        form_layout.addRow("الحالة العامة:", self.etat_combo)
        
        self.dommages_input = QTextEdit()
        self.dommages_input.setMaximumHeight(80)
        self.dommages_input.setPlaceholderText("وصف الأضرار إن وجدت...")
        form_layout.addRow("الأضرار:", self.dommages_input)
        
        self.recommandations_input = QTextEdit()
        self.recommandations_input.setMaximumHeight(80)
        form_layout.addRow("التوصيات:", self.recommandations_input)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 حفظ الفحص")
        save_btn.setObjectName("addBtn")
        save_btn.clicked.connect(self.save_inspection)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("❌ إلغاء")
        cancel_btn.setObjectName("deleteBtn")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def save_inspection(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            profondeur = self.profondeur_input.value()
            
            cursor.execute('''
                UPDATE pneumatiques 
                SET profondeur_sculpture = ?
                WHERE id = ?
            ''', (profondeur, self.tire_id))
            
            cursor.execute('''
                INSERT INTO pneu_inspections (
                    pneu_id, date_inspection, profondeur_sculpture, pression,
                    etat_general, dommages, recommandations
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.tire_id,
                self.date_inspection.date().toString("yyyy-MM-dd"),
                profondeur,
                self.pression_input.value(),
                self.etat_combo.currentText(),
                self.dommages_input.toPlainText().strip(),
                self.recommandations_input.toPlainText().strip()
            ))
            
            if profondeur < 3.0:
                cursor.execute('''
                    UPDATE pneumatiques 
                    SET statut = 'Usé'
                    WHERE id = ?
                ''', (self.tire_id,))
            
            conn.commit()
            QMessageBox.information(self, "نجح", "تم حفظ الفحص بنجاح")
            self.accept()
        
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل الحفظ: {str(e)}")
        finally:
            conn.close()
