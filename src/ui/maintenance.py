from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QLineEdit, QDialog, QFormLayout,
    QMessageBox, QComboBox, QDateEdit, QDoubleSpinBox, QTextEdit, 
    QSpinBox, QListWidget, QListWidgetItem, QGroupBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.database.db import Database
from src.utils.localization import translator
from datetime import datetime

class MaintenanceWidget(QWidget):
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
        self.add_btn.clicked.connect(self.add_maintenance)
        btn_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton()
        self.edit_btn.setObjectName("editBtn")
        self.edit_btn.clicked.connect(self.edit_maintenance)
        btn_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton()
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.delete_maintenance)
        btn_layout.addWidget(self.delete_btn)
        
        self.refresh_btn = QPushButton()
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(self.refresh_btn)
        
        self.history_btn = QPushButton()
        self.history_btn.setObjectName("refreshBtn")
        self.history_btn.clicked.connect(self.show_history)
        btn_layout.addWidget(self.history_btn)
        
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
            self.title.setText("🔧 إدارة الصيانة")
            self.add_btn.setText("➕ إضافة صيانة")
            self.edit_btn.setText("✏️ تعديل")
            self.delete_btn.setText("❌ حذف")
            self.refresh_btn.setText("🔄 تحديث")
            self.history_btn.setText("📜 السجل")
            self.search_input.setPlaceholderText("🔍 بحث...")
            self.status_label.setText("الحالة:")
            self.status_filter.clear()
            self.status_filter.addItems(["الكل", "مخططة", "قيد التنفيذ", "منتهية", "ملغاة"])
            self.table.setHorizontalHeaderLabels([
                "ID", "الحافلة", "التاريخ", "النوع", "الوصف", "التكلفة",
                "المدة (ساعة)", "الحالة", "الأولوية", "الورشة", "ملاحظات"
            ])
        elif lang == 'FR':
            self.title.setText("🔧 Gestion de Maintenance")
            self.add_btn.setText("➕ Ajouter Maintenance")
            self.edit_btn.setText("✏️ Modifier")
            self.delete_btn.setText("❌ Supprimer")
            self.refresh_btn.setText("🔄 Actualiser")
            self.history_btn.setText("📜 Historique")
            self.search_input.setPlaceholderText("🔍 Rechercher...")
            self.status_label.setText("Statut:")
            self.status_filter.clear()
            self.status_filter.addItems(["Tous", "Planifiée", "En cours", "Terminée", "Annulée"])
            self.table.setHorizontalHeaderLabels([
                "ID", "Bus", "Date", "Type", "Description", "Coût",
                "Durée (h)", "Statut", "Priorité", "Atelier", "Notes"
            ])
        else:
            self.title.setText("🔧 Maintenance Management")
            self.add_btn.setText("➕ Add Maintenance")
            self.edit_btn.setText("✏️ Edit")
            self.delete_btn.setText("❌ Delete")
            self.refresh_btn.setText("🔄 Refresh")
            self.history_btn.setText("📜 History")
            self.search_input.setPlaceholderText("🔍 Search...")
            self.status_label.setText("Status:")
            self.status_filter.clear()
            self.status_filter.addItems(["All", "Planned", "In Progress", "Completed", "Cancelled"])
            self.table.setHorizontalHeaderLabels([
                "ID", "Bus", "Date", "Type", "Description", "Cost",
                "Duration (h)", "Status", "Priority", "Workshop", "Notes"
            ])
    
    def load_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.id, v.numero_parc, m.date_maintenance, m.type_maintenance,
                   m.description, m.cout_total, m.duree_heures, m.statut,
                   m.priorite, m.atelier, m.notes
            FROM maintenances m
            JOIN vehicules v ON m.vehicule_id = v.id
            ORDER BY m.date_maintenance DESC
        ''')
        
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                if j == 2 and value:
                    text = value.split()[0]
                elif j == 5:
                    text = f"{float(value):.2f} DZD" if value else "0.00 DZD"
                elif j == 6:
                    text = f"{float(value):.1f}h" if value else "--"
                else:
                    text = str(value) if value is not None else ""
                
                item = QTableWidgetItem(text)
                if j == 0:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                
                if j == 7:
                    if value == "Terminée":
                        item.setBackground(Qt.GlobalColor.green)
                    elif value == "En cours":
                        item.setBackground(Qt.GlobalColor.yellow)
                    elif value == "Planifiée":
                        item.setBackground(Qt.GlobalColor.cyan)
                
                self.table.setItem(i, j, item)
        
        conn.close()
        self.table.resizeColumnsToContents()
    
    def filter_data(self):
        search_text = self.search_input.text().lower()
        status = self.status_filter.currentText()
        
        for i in range(self.table.rowCount()):
            show_row = True
            
            if status != "الكل":
                status_item = self.table.item(i, 7)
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
    
    def add_maintenance(self):
        dialog = MaintenanceDialog(self.db, self)
        if dialog.exec():
            self.load_data()
    
    def edit_maintenance(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            lang = translator.get_language_code()
            if lang == 'AR':
                QMessageBox.warning(self, "تحذير", "الرجاء اختيار سجل للتعديل")
            elif lang == 'FR':
                QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un enregistrement à modifier")
            else:
                QMessageBox.warning(self, "Warning", "Please select a record to edit")
            return
        
        maintenance_id = int(self.table.item(current_row, 0).text())
        dialog = MaintenanceDialog(self.db, self, maintenance_id)
        if dialog.exec():
            self.load_data()
    
    def delete_maintenance(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            lang = translator.get_language_code()
            if lang == 'AR':
                QMessageBox.warning(self, "تحذير", "الرجاء اختيار سجل للحذف")
            elif lang == 'FR':
                QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un enregistrement à supprimer")
            else:
                QMessageBox.warning(self, "Warning", "Please select a record to delete")
            return
        
        maintenance_id = int(self.table.item(current_row, 0).text())
        
        lang = translator.get_language_code()
        if lang == 'AR':
            title, msg = "تأكيد الحذف", "هل أنت متأكد من حذف سجل الصيانة؟"
        elif lang == 'FR':
            title, msg = "Confirmer la suppression", "Êtes-vous sûr de supprimer cet enregistrement de maintenance ?"
        else:
            title, msg = "Confirm Deletion", "Are you sure you want to delete this maintenance record?"
        
        reply = QMessageBox.question(
            self, title, msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM maintenance_pieces WHERE maintenance_id = ?", (maintenance_id,))
            cursor.execute("DELETE FROM maintenances WHERE id = ?", (maintenance_id,))
            conn.commit()
            conn.close()
            self.load_data()
    
    def show_history(self):
        dialog = MaintenanceHistoryDialog(self.db, self)
        dialog.exec()


class MaintenanceDialog(QDialog):
    def __init__(self, db, parent=None, maintenance_id=None):
        super().__init__(parent)
        self.db = db
        self.maintenance_id = maintenance_id
        lang = translator.get_language_code()
        if lang == 'AR':
            self.setWindowTitle("إضافة صيانة" if maintenance_id is None else "تعديل صيانة")
        elif lang == 'FR':
            self.setWindowTitle("Ajouter Maintenance" if maintenance_id is None else "Modifier Maintenance")
        else:
            self.setWindowTitle("Add Maintenance" if maintenance_id is None else "Edit Maintenance")
        self.setMinimumWidth(700)
        self.pieces_list = []
        self.init_ui()
        
        if maintenance_id:
            self.load_maintenance_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.vehicle_label = QLabel()
        self.vehicle_combo = QComboBox()
        self.load_vehicles()
        form_layout.addRow(self.vehicle_label, self.vehicle_combo)
        
        self.date_label = QLabel()
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        form_layout.addRow(self.date_label, self.date_input)
        
        self.type_combo = QComboBox()
        self.type_label = QLabel()
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "Révision périodique",
            "Réparation moteur",
            "Réparation freins",
            "Réparation transmission",
            "Réparation électrique",
            "Vidange",
            "Changement filtres",
            "Réparation suspension",
            "Réparation carrosserie",
            "Autre"
        ])
        form_layout.addRow(self.type_label, self.type_combo)
        
        self.desc_label = QLabel()
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(60)
        form_layout.addRow(self.desc_label, self.description_input)
        
        self.km_label = QLabel()
        self.kilometrage_input = QSpinBox()
        self.kilometrage_input.setRange(0, 9999999)
        self.kilometrage_input.setSuffix(" km")
        form_layout.addRow(self.km_label, self.kilometrage_input)
        
        self.statut_label = QLabel()
        self.statut_combo = QComboBox()
        self.statut_combo.addItems(["Planifiée", "En cours", "Terminée", "Annulée"])
        form_layout.addRow(self.statut_label, self.statut_combo)
        
        self.priorite_label = QLabel()
        self.priorite_combo = QComboBox()
        self.priorite_combo.addItems(["Basse", "Normale", "Haute", "Urgente"])
        self.priorite_combo.setCurrentText("Normale")
        form_layout.addRow(self.priorite_label, self.priorite_combo)
        
        self.duree_label = QLabel()
        self.duree_input = QDoubleSpinBox()
        self.duree_input.setRange(0, 1000)
        self.duree_input.setDecimals(1)
        self.duree_input.setSuffix(" h")
        form_layout.addRow(self.duree_label, self.duree_input)
        
        self.atelier_label = QLabel()
        self.atelier_input = QLineEdit()
        form_layout.addRow(self.atelier_label, self.atelier_input)
        
        self.tech_label = QLabel()
        self.technicien_input = QLineEdit()
        form_layout.addRow(self.tech_label, self.technicien_input)
        
        self.labor_label = QLabel()
        self.main_oeuvre_input = QDoubleSpinBox()
        self.main_oeuvre_input.setRange(0, 1000000)
        self.main_oeuvre_input.setDecimals(2)
        self.main_oeuvre_input.setSuffix(" DZD")
        self.main_oeuvre_input.valueChanged.connect(self.calculate_total)
        form_layout.addRow(self.labor_label, self.main_oeuvre_input)
        
        self.bon_label = QLabel()
        self.bon_input = QLineEdit()
        form_layout.addRow(self.bon_label, self.bon_input)
        
        layout.addLayout(form_layout)
        
        self.pieces_group = QGroupBox()
        pieces_layout = QVBoxLayout()
        
        pieces_btn_layout = QHBoxLayout()
        
        self.add_piece_btn = QPushButton()
        self.add_piece_btn.setObjectName("addBtn")
        self.add_piece_btn.clicked.connect(self.add_piece)
        pieces_btn_layout.addWidget(self.add_piece_btn)
        
        self.remove_piece_btn = QPushButton()
        self.remove_piece_btn.setObjectName("deleteBtn")
        self.remove_piece_btn.clicked.connect(self.remove_piece)
        pieces_btn_layout.addWidget(self.remove_piece_btn)
        
        pieces_btn_layout.addStretch()
        pieces_layout.addLayout(pieces_btn_layout)
        
        self.pieces_table = QTableWidget()
        self.pieces_table.setColumnCount(4)
        self.pieces_table.setMaximumHeight(150)
        pieces_layout.addWidget(self.pieces_table)
        
        self.pieces_group.setLayout(pieces_layout)
        layout.addWidget(self.pieces_group)
        
        totals_layout = QHBoxLayout()
        self.parts_cost_title = QLabel()
        totals_layout.addWidget(self.parts_cost_title)
        self.pieces_cost_label = QLabel("0.00 DZD")
        self.pieces_cost_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        totals_layout.addWidget(self.pieces_cost_label)
        
        self.separator_label = QLabel("   |   ")
        totals_layout.addWidget(self.separator_label)
        self.total_cost_title = QLabel()
        totals_layout.addWidget(self.total_cost_title)
        self.total_cost_label = QLabel("0.00 DZD")
        self.total_cost_label.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        self.total_cost_label.setStyleSheet("color: #0078d4;")
        totals_layout.addWidget(self.total_cost_label)
        totals_layout.addStretch()
        
        layout.addLayout(totals_layout)
        
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(60)
        layout.addWidget(self.notes_input)
        
        btn_layout = QHBoxLayout()
        
        self.save_btn = QPushButton()
        self.save_btn.setObjectName("addBtn")
        self.save_btn.clicked.connect(self.save)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton()
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.refresh_dialog_ui()
    
    def load_vehicles(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, numero_parc, immatriculation, kilometrage_actuel
            FROM vehicules
            WHERE actif = 1
            ORDER BY numero_parc
        ''')
        
        for row in cursor.fetchall():
            self.vehicle_combo.addItem(
                f"{row['numero_parc']} - {row['immatriculation']}",
                (row['id'], row['kilometrage_actuel'])
            )
        
        conn.close()
    
    def add_piece(self):
        dialog = PieceSelectionDialog(self.db, self)
        if dialog.exec():
            piece_data = dialog.get_piece_data()
            if piece_data:
                self.pieces_list.append(piece_data)
                self.update_pieces_table()
    
    def remove_piece(self):
        current_row = self.pieces_table.currentRow()
        if current_row >= 0:
            del self.pieces_list[current_row]
            self.update_pieces_table()
    
    def update_pieces_table(self):
        self.pieces_table.setRowCount(len(self.pieces_list))
        
        for i, piece in enumerate(self.pieces_list):
            self.pieces_table.setItem(i, 0, QTableWidgetItem(piece['nom']))
            self.pieces_table.setItem(i, 1, QTableWidgetItem(str(piece['quantite'])))
            self.pieces_table.setItem(i, 2, QTableWidgetItem(f"{piece['prix']:.2f}"))
            self.pieces_table.setItem(i, 3, QTableWidgetItem(f"{piece['montant']:.2f}"))
        
        self.calculate_total()
    
    def refresh_dialog_ui(self):
        lang = translator.get_language_code()
        
        if lang == 'AR':
            self.vehicle_label.setText("الحافلة:")
            self.date_label.setText("تاريخ الصيانة:")
            self.type_label.setText("نوع الصيانة:")
            self.desc_label.setText("الوصف:")
            self.km_label.setText("الكيلومتراج:")
            self.statut_label.setText("الحالة:")
            self.priorite_label.setText("الأولوية:")
            self.duree_label.setText("المدة:")
            self.atelier_label.setText("الورشة:")
            self.tech_label.setText("التقني:")
            self.labor_label.setText("تكلفة اليد العاملة:")
            self.bon_label.setText("رقم أمر الشغل:")
            self.pieces_group.setTitle("قطع الغيار المستخدمة")
            self.add_piece_btn.setText("➕ إضافة قطعة")
            self.remove_piece_btn.setText("➖ إزالة")
            self.pieces_table.setHorizontalHeaderLabels(["القطعة", "الكمية", "السعر", "المجموع"])
            self.parts_cost_title.setText("تكلفة القطع:")
            self.total_cost_title.setText("التكلفة الإجمالية:")
            self.notes_input.setPlaceholderText("ملاحظات إضافية...")
            self.save_btn.setText("💾 حفظ")
            self.cancel_btn.setText("❌ إلغاء")
        elif lang == 'FR':
            self.vehicle_label.setText("Véhicule:")
            self.date_label.setText("Date maintenance:")
            self.type_label.setText("Type de maintenance:")
            self.desc_label.setText("Description:")
            self.km_label.setText("Kilométrage:")
            self.statut_label.setText("Statut:")
            self.priorite_label.setText("Priorité:")
            self.duree_label.setText("Durée:")
            self.atelier_label.setText("Atelier:")
            self.tech_label.setText("Technicien:")
            self.labor_label.setText("Coût main d'œuvre:")
            self.bon_label.setText("N° bon de travail:")
            self.pieces_group.setTitle("Pièces utilisées")
            self.add_piece_btn.setText("➕ Ajouter pièce")
            self.remove_piece_btn.setText("➖ Retirer")
            self.pieces_table.setHorizontalHeaderLabels(["Pièce", "Qté", "Prix", "Total"])
            self.parts_cost_title.setText("Coût pièces:")
            self.total_cost_title.setText("Coût total:")
            self.notes_input.setPlaceholderText("Notes supplémentaires...")
            self.save_btn.setText("💾 Enregistrer")
            self.cancel_btn.setText("❌ Annuler")
        else:
            self.vehicle_label.setText("Vehicle:")
            self.date_label.setText("Maintenance date:")
            self.type_label.setText("Maintenance type:")
            self.desc_label.setText("Description:")
            self.km_label.setText("Mileage:")
            self.statut_label.setText("Status:")
            self.priorite_label.setText("Priority:")
            self.duree_label.setText("Duration:")
            self.atelier_label.setText("Workshop:")
            self.tech_label.setText("Technician:")
            self.labor_label.setText("Labor cost:")
            self.bon_label.setText("Work order No:")
            self.pieces_group.setTitle("Parts used")
            self.add_piece_btn.setText("➕ Add part")
            self.remove_piece_btn.setText("➖ Remove")
            self.pieces_table.setHorizontalHeaderLabels(["Part", "Qty", "Price", "Total"])
            self.parts_cost_title.setText("Parts cost:")
            self.total_cost_title.setText("Total cost:")
            self.notes_input.setPlaceholderText("Additional notes...")
            self.save_btn.setText("💾 Save")
            self.cancel_btn.setText("❌ Cancel")
    
    def calculate_total(self):
        pieces_cost = sum(p['montant'] for p in self.pieces_list)
        main_oeuvre = self.main_oeuvre_input.value()
        total = pieces_cost + main_oeuvre
        
        self.pieces_cost_label.setText(f"{pieces_cost:.2f} DZD")
        self.total_cost_label.setText(f"{total:.2f} DZD")
    
    def load_maintenance_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM maintenances WHERE id = ?", (self.maintenance_id,))
        row = cursor.fetchone()
        
        if row:
            for i in range(self.vehicle_combo.count()):
                if self.vehicle_combo.itemData(i)[0] == row['vehicule_id']:
                    self.vehicle_combo.setCurrentIndex(i)
                    break
            
            if row['date_maintenance']:
                date = QDate.fromString(row['date_maintenance'].split()[0], "yyyy-MM-dd")
                self.date_input.setDate(date)
            
            self.type_combo.setCurrentText(row['type_maintenance'] or "Autre")
            self.description_input.setText(row['description'] or "")
            self.kilometrage_input.setValue(row['kilometrage'] or 0)
            self.statut_combo.setCurrentText(row['statut'] or "Planifiée")
            self.priorite_combo.setCurrentText(row['priorite'] or "Normale")
            self.duree_input.setValue(row['duree_heures'] or 0)
            self.atelier_input.setText(row['atelier'] or "")
            self.technicien_input.setText(row['technicien'] or "")
            self.main_oeuvre_input.setValue(row['cout_main_oeuvre'] or 0)
            self.bon_input.setText(row['bon_travail'] or "")
            self.notes_input.setText(row['notes'] or "")
            
            cursor.execute('''
                SELECT mp.*, a.nom
                FROM maintenance_pieces mp
                JOIN articles a ON mp.article_id = a.id
                WHERE mp.maintenance_id = ?
            ''', (self.maintenance_id,))
            
            for piece_row in cursor.fetchall():
                self.pieces_list.append({
                    'article_id': piece_row['article_id'],
                    'nom': piece_row['nom'],
                    'quantite': piece_row['quantite'],
                    'prix': piece_row['prix_unitaire'],
                    'montant': piece_row['montant']
                })
            
            self.update_pieces_table()
        
        conn.close()
    
    def save(self):
        vehicle_data = self.vehicle_combo.currentData()
        if not vehicle_data:
            QMessageBox.warning(self, "خطأ", "الرجاء اختيار حافلة")
            return
        
        vehicle_id = vehicle_data[0]
        
        pieces_cost = sum(p['montant'] for p in self.pieces_list)
        main_oeuvre = self.main_oeuvre_input.value()
        total = pieces_cost + main_oeuvre
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.maintenance_id is None:
                cursor.execute('''
                    INSERT INTO maintenances (
                        vehicule_id, date_maintenance, kilometrage, type_maintenance,
                        description, cout_main_oeuvre, cout_pieces, cout_total,
                        duree_heures, atelier, technicien, statut, priorite,
                        bon_travail, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    vehicle_id, self.date_input.date().toString("yyyy-MM-dd"),
                    self.kilometrage_input.value(), self.type_combo.currentText(),
                    self.description_input.toPlainText(), main_oeuvre, pieces_cost, total,
                    self.duree_input.value(), self.atelier_input.text(),
                    self.technicien_input.text(), self.statut_combo.currentText(),
                    self.priorite_combo.currentText(), self.bon_input.text(),
                    self.notes_input.toPlainText()
                ))
                
                maintenance_id = cursor.lastrowid
            else:
                cursor.execute('''
                    UPDATE maintenances SET
                        vehicule_id=?, date_maintenance=?, kilometrage=?, type_maintenance=?,
                        description=?, cout_main_oeuvre=?, cout_pieces=?, cout_total=?,
                        duree_heures=?, atelier=?, technicien=?, statut=?, priorite=?,
                        bon_travail=?, notes=?
                    WHERE id=?
                ''', (
                    vehicle_id, self.date_input.date().toString("yyyy-MM-dd"),
                    self.kilometrage_input.value(), self.type_combo.currentText(),
                    self.description_input.toPlainText(), main_oeuvre, pieces_cost, total,
                    self.duree_input.value(), self.atelier_input.text(),
                    self.technicien_input.text(), self.statut_combo.currentText(),
                    self.priorite_combo.currentText(), self.bon_input.text(),
                    self.notes_input.toPlainText(), self.maintenance_id
                ))
                
                maintenance_id = self.maintenance_id
                cursor.execute("DELETE FROM maintenance_pieces WHERE maintenance_id = ?", (maintenance_id,))
            
            for piece in self.pieces_list:
                cursor.execute('''
                    INSERT INTO maintenance_pieces (
                        maintenance_id, article_id, quantite, prix_unitaire, montant
                    ) VALUES (?, ?, ?, ?, ?)
                ''', (
                    maintenance_id, piece['article_id'], piece['quantite'],
                    piece['prix'], piece['montant']
                ))
            
            conn.commit()
            conn.close()
            QMessageBox.information(self, "نجاح", "تم حفظ البيانات بنجاح")
            self.accept()
            
        except Exception as e:
            conn.close()
            QMessageBox.critical(self, "خطأ", f"فشل الحفظ: {str(e)}")


class PieceSelectionDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("اختيار قطعة غيار")
        self.setMinimumWidth(500)
        self.selected_piece = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        search_input = QLineEdit()
        search_input.setPlaceholderText("🔍 بحث عن قطعة...")
        search_input.textChanged.connect(self.filter_pieces)
        layout.addWidget(search_input)
        
        self.pieces_list = QListWidget()
        self.load_pieces()
        layout.addWidget(self.pieces_list)
        
        form_layout = QFormLayout()
        
        self.quantite_input = QSpinBox()
        self.quantite_input.setRange(1, 1000)
        self.quantite_input.setValue(1)
        self.quantite_input.valueChanged.connect(self.calculate_montant)
        form_layout.addRow("الكمية:", self.quantite_input)
        
        self.prix_input = QDoubleSpinBox()
        self.prix_input.setRange(0, 1000000)
        self.prix_input.setDecimals(2)
        self.prix_input.setSuffix(" DZD")
        self.prix_input.valueChanged.connect(self.calculate_montant)
        form_layout.addRow("السعر:", self.prix_input)
        
        self.montant_label = QLabel("0.00 DZD")
        self.montant_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        form_layout.addRow("المجموع:", self.montant_label)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        
        select_btn = QPushButton("✅ اختيار")
        select_btn.setObjectName("addBtn")
        select_btn.clicked.connect(self.select_piece)
        btn_layout.addWidget(select_btn)
        
        cancel_btn = QPushButton("❌ إلغاء")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def load_pieces(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, nom, code, prix_unitaire, stock_actuel
            FROM articles
            WHERE actif = 1
            ORDER BY nom
        ''')
        
        for row in cursor.fetchall():
            item = QListWidgetItem(f"{row['nom']} ({row['code']}) - Stock: {row['stock_actuel']} - {row['prix_unitaire']:.2f} DZD")
            item.setData(Qt.ItemDataRole.UserRole, {
                'id': row['id'],
                'nom': row['nom'],
                'prix': row['prix_unitaire']
            })
            self.pieces_list.addItem(item)
        
        conn.close()
    
    def filter_pieces(self, text):
        for i in range(self.pieces_list.count()):
            item = self.pieces_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())
    
    def calculate_montant(self):
        montant = self.quantite_input.value() * self.prix_input.value()
        self.montant_label.setText(f"{montant:.2f} DZD")
    
    def select_piece(self):
        current_item = self.pieces_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار قطعة")
            return
        
        piece_data = current_item.data(Qt.ItemDataRole.UserRole)
        
        self.selected_piece = {
            'article_id': piece_data['id'],
            'nom': piece_data['nom'],
            'quantite': self.quantite_input.value(),
            'prix': self.prix_input.value() if self.prix_input.value() > 0 else piece_data['prix'],
            'montant': self.quantite_input.value() * (self.prix_input.value() if self.prix_input.value() > 0 else piece_data['prix'])
        }
        
        self.accept()
    
    def get_piece_data(self):
        return self.selected_piece


class MaintenanceHistoryDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("سجل الصيانة")
        self.setMinimumSize(800, 500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("📜 سجل الصيانة حسب الحافلة")
        title.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                v.numero_parc,
                v.immatriculation,
                COUNT(m.id) as nombre_maintenances,
                SUM(m.cout_total) as total_cout,
                MAX(m.date_maintenance) as derniere_maintenance
            FROM vehicules v
            LEFT JOIN maintenances m ON v.id = m.vehicule_id
            WHERE v.actif = 1
            GROUP BY v.id
            ORDER BY total_cout DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels([
            "الحافلة", "الإمتياز", "عدد الصيانات", "التكلفة الإجمالية", "آخر صيانة"
        ])
        table.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            table.setItem(i, 0, QTableWidgetItem(row['numero_parc'] or ""))
            table.setItem(i, 1, QTableWidgetItem(row['immatriculation'] or ""))
            table.setItem(i, 2, QTableWidgetItem(str(row['nombre_maintenances'] or 0)))
            table.setItem(i, 3, QTableWidgetItem(f"{row['total_cout'] or 0:.2f} DZD"))
            
            if row['derniere_maintenance']:
                table.setItem(i, 4, QTableWidgetItem(row['derniere_maintenance'].split()[0]))
            else:
                table.setItem(i, 4, QTableWidgetItem("--"))
        
        table.resizeColumnsToContents()
        layout.addWidget(table)
        
        close_btn = QPushButton("إغلاق")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
