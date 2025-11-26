from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QLineEdit, QDialog, QFormLayout,
    QMessageBox, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QTextEdit
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.database.db import Database
from src.utils.localization import translator
from datetime import datetime

class VehiclesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.title = QLabel(f"🚌 {translator.translate('vehicles')}")
        self.title.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        layout.addWidget(self.title)
        
        btn_layout = QHBoxLayout()
        
        self.add_btn = QPushButton(f"➕ {translator.translate('add')}")
        self.add_btn.setObjectName("addBtn")
        self.add_btn.clicked.connect(self.add_vehicle)
        btn_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton(f"✏️ {translator.translate('edit')}")
        self.edit_btn.setObjectName("editBtn")
        self.edit_btn.clicked.connect(self.edit_vehicle)
        btn_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton(f"❌ {translator.translate('delete')}")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.delete_vehicle)
        btn_layout.addWidget(self.delete_btn)
        
        self.refresh_btn = QPushButton(f"🔄 {translator.translate('refresh')}")
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(self.refresh_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(f"🔍 {translator.translate('search')}...")
        self.search_input.textChanged.connect(self.filter_data)
        layout.addWidget(self.search_input)
        
        self.table = QTableWidget()
        self.table.setColumnCount(12)
        self.update_table_headers()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def update_table_headers(self):
        self.table.setHorizontalHeaderLabels([
            "ID",
            translator.translate('vehicle_number'),
            translator.translate('registration'),
            translator.translate('vehicle_type'),
            translator.translate('brand'),
            translator.translate('model'),
            translator.translate('year'),
            translator.translate('current_km'),
            translator.translate('status'),
            translator.translate('fuel_type'),
            translator.translate('avg_consumption'),
            translator.translate('notes')
        ])
    
    def load_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, numero_parc, immatriculation, type_vehicule, marque, modele,
                   annee, kilometrage_actuel, statut, carburant_type, consommation_moyenne, notes
            FROM vehicules
            WHERE actif = 1
            ORDER BY numero_parc
        ''')
        
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                item = QTableWidgetItem(str(value) if value is not None else "")
                if j == 0:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(i, j, item)
        
        conn.close()
        self.table.resizeColumnsToContents()
    
    def filter_data(self):
        search_text = self.search_input.text().lower()
        for i in range(self.table.rowCount()):
            match = False
            for j in range(self.table.columnCount()):
                item = self.table.item(i, j)
                if item and search_text in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(i, not match)
    
    def add_vehicle(self):
        dialog = VehicleDialog(self.db, self)
        if dialog.exec():
            self.load_data()
    
    def edit_vehicle(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, translator.translate('warning'), translator.translate('select_vehicle_edit'))
            return
        
        vehicle_id = int(self.table.item(current_row, 0).text())
        dialog = VehicleDialog(self.db, self, vehicle_id)
        if dialog.exec():
            self.load_data()
    
    def delete_vehicle(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, translator.translate('warning'), translator.translate('select_vehicle_delete'))
            return
        
        vehicle_id = int(self.table.item(current_row, 0).text())
        numero = self.table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, translator.translate('confirm_delete'),
            translator.translate('confirm_delete_vehicle').format(numero),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE vehicules SET actif = 0 WHERE id = ?", (vehicle_id,))
            conn.commit()
            conn.close()
            self.load_data()
    
    def refresh_ui(self):
        """Refresh UI on language change"""
        self.title.setText(f"🚌 {translator.translate('vehicles')}")
        self.add_btn.setText(f"➕ {translator.translate('add')}")
        self.edit_btn.setText(f"✏️ {translator.translate('edit')}")
        self.delete_btn.setText(f"❌ {translator.translate('delete')}")
        self.refresh_btn.setText(f"🔄 {translator.translate('refresh')}")
        self.search_input.setPlaceholderText(f"🔍 {translator.translate('search')}...")
        self.update_table_headers()
        self.load_data()


class VehicleDialog(QDialog):
    def __init__(self, db, parent=None, vehicle_id=None):
        super().__init__(parent)
        self.db = db
        self.vehicle_id = vehicle_id
        title = translator.translate('add_vehicle') if vehicle_id is None else translator.translate('edit_vehicle')
        self.setWindowTitle(title)
        self.setMinimumWidth(600)
        self.init_ui()
        
        if vehicle_id:
            self.load_vehicle_data()
    
    def init_ui(self):
        layout = QFormLayout()
        
        self.numero_parc_input = QLineEdit()
        layout.addRow(f"{translator.translate('vehicle_number')}:", self.numero_parc_input)
        
        self.immatriculation_input = QLineEdit()
        layout.addRow(f"{translator.translate('registration')}:", self.immatriculation_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Bus", "Minibus", "Camion", "Voiture"])
        layout.addRow(f"{translator.translate('vehicle_type')}:", self.type_combo)
        
        self.marque_input = QLineEdit()
        layout.addRow(f"{translator.translate('brand')}:", self.marque_input)
        
        self.modele_input = QLineEdit()
        layout.addRow(f"{translator.translate('model')}:", self.modele_input)
        
        self.annee_input = QSpinBox()
        self.annee_input.setRange(1990, 2030)
        self.annee_input.setValue(datetime.now().year)
        layout.addRow(f"{translator.translate('year')}:", self.annee_input)
        
        self.capacite_input = QSpinBox()
        self.capacite_input.setRange(1, 100)
        self.capacite_input.setValue(50)
        layout.addRow(f"{translator.translate('seats_capacity')}:", self.capacite_input)
        
        self.chassis_input = QLineEdit()
        layout.addRow(f"{translator.translate('chassis_number')}:", self.chassis_input)
        
        self.moteur_input = QLineEdit()
        layout.addRow(f"{translator.translate('engine_number')}:", self.moteur_input)
        
        self.date_acquisition = QDateEdit()
        self.date_acquisition.setDate(QDate.currentDate())
        self.date_acquisition.setCalendarPopup(True)
        layout.addRow(f"{translator.translate('acquisition_date')}:", self.date_acquisition)
        
        self.valeur_input = QDoubleSpinBox()
        self.valeur_input.setRange(0, 10000000)
        self.valeur_input.setDecimals(2)
        self.valeur_input.setSuffix(" DZD")
        layout.addRow(f"{translator.translate('purchase_value')}:", self.valeur_input)
        
        self.kilometrage_input = QSpinBox()
        self.kilometrage_input.setRange(0, 9999999)
        self.kilometrage_input.setSuffix(" km")
        layout.addRow(f"{translator.translate('current_km')}:", self.kilometrage_input)
        
        self.statut_combo = QComboBox()
        self.statut_combo.addItems(["En service", "En maintenance", "Hors service", "En réparation"])
        layout.addRow(f"{translator.translate('status')}:", self.statut_combo)
        
        self.couleur_input = QLineEdit()
        layout.addRow(f"{translator.translate('color')}:", self.couleur_input)
        
        self.carburant_combo = QComboBox()
        self.carburant_combo.addItems(["Diesel", "Essence", "GPL", "Électrique", "Hybride"])
        layout.addRow(f"{translator.translate('fuel_type')}:", self.carburant_combo)
        
        self.capacite_reservoir_input = QDoubleSpinBox()
        self.capacite_reservoir_input.setRange(0, 1000)
        self.capacite_reservoir_input.setDecimals(1)
        self.capacite_reservoir_input.setSuffix(" L")
        layout.addRow(f"{translator.translate('tank_capacity')}:", self.capacite_reservoir_input)
        
        self.consommation_input = QDoubleSpinBox()
        self.consommation_input.setRange(0, 100)
        self.consommation_input.setDecimals(2)
        self.consommation_input.setSuffix(" L/100km")
        layout.addRow(f"{translator.translate('avg_consumption')}:", self.consommation_input)
        
        self.assurance_numero_input = QLineEdit()
        layout.addRow(f"{translator.translate('insurance_number')}:", self.assurance_numero_input)
        
        self.assurance_echeance = QDateEdit()
        self.assurance_echeance.setDate(QDate.currentDate().addYears(1))
        self.assurance_echeance.setCalendarPopup(True)
        layout.addRow(f"{translator.translate('insurance_expiry')}:", self.assurance_echeance)
        
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        layout.addRow(f"{translator.translate('notes')}:", self.notes_input)
        
        btn_layout = QHBoxLayout()
        
        save_btn = QPushButton(f"💾 {translator.translate('save')}")
        save_btn.setObjectName("addBtn")
        save_btn.clicked.connect(self.save)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton(f"❌ {translator.translate('cancel')}")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addRow(btn_layout)
        self.setLayout(layout)
    
    def load_vehicle_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicules WHERE id = ?", (self.vehicle_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            self.numero_parc_input.setText(row['numero_parc'] or "")
            self.immatriculation_input.setText(row['immatriculation'] or "")
            self.type_combo.setCurrentText(row['type_vehicule'] or "Bus")
            self.marque_input.setText(row['marque'] or "")
            self.modele_input.setText(row['modele'] or "")
            self.annee_input.setValue(row['annee'] or datetime.now().year)
            self.capacite_input.setValue(row['capacite_passagers'] or 50)
            self.chassis_input.setText(row['numero_chassis'] or "")
            self.moteur_input.setText(row['numero_moteur'] or "")
            self.valeur_input.setValue(row['valeur_acquisition'] or 0)
            self.kilometrage_input.setValue(row['kilometrage_actuel'] or 0)
            self.statut_combo.setCurrentText(row['statut'] or "En service")
            self.couleur_input.setText(row['couleur'] or "")
            self.carburant_combo.setCurrentText(row['carburant_type'] or "Diesel")
            self.capacite_reservoir_input.setValue(row['capacite_reservoir'] or 0)
            self.consommation_input.setValue(row['consommation_moyenne'] or 0)
            self.assurance_numero_input.setText(row['assurance_numero'] or "")
            self.notes_input.setText(row['notes'] or "")
            
            if row['date_acquisition']:
                date = QDate.fromString(row['date_acquisition'].split()[0], "yyyy-MM-dd")
                self.date_acquisition.setDate(date)
            
            if row['assurance_echeance']:
                date = QDate.fromString(row['assurance_echeance'].split()[0], "yyyy-MM-dd")
                self.assurance_echeance.setDate(date)
    
    def save(self):
        numero_parc = self.numero_parc_input.text().strip()
        immatriculation = self.immatriculation_input.text().strip()
        
        if not numero_parc or not immatriculation:
            QMessageBox.warning(self, translator.translate('error'), translator.translate('enter_vehicle_registration'))
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.vehicle_id is None:
                cursor.execute('''
                    INSERT INTO vehicules (
                        numero_parc, immatriculation, marque, modele, annee, type_vehicule,
                        capacite_passagers, numero_chassis, numero_moteur, date_acquisition,
                        valeur_acquisition, kilometrage_actuel, statut, couleur, carburant_type,
                        capacite_reservoir, consommation_moyenne, assurance_numero, assurance_echeance, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    numero_parc, immatriculation, self.marque_input.text(), self.modele_input.text(),
                    self.annee_input.value(), self.type_combo.currentText(), self.capacite_input.value(),
                    self.chassis_input.text(), self.moteur_input.text(),
                    self.date_acquisition.date().toString("yyyy-MM-dd"),
                    self.valeur_input.value(), self.kilometrage_input.value(), self.statut_combo.currentText(),
                    self.couleur_input.text(), self.carburant_combo.currentText(),
                    self.capacite_reservoir_input.value(), self.consommation_input.value(),
                    self.assurance_numero_input.text(), self.assurance_echeance.date().toString("yyyy-MM-dd"),
                    self.notes_input.toPlainText()
                ))
            else:
                cursor.execute('''
                    UPDATE vehicules SET
                        numero_parc=?, immatriculation=?, marque=?, modele=?, annee=?, type_vehicule=?,
                        capacite_passagers=?, numero_chassis=?, numero_moteur=?, date_acquisition=?,
                        valeur_acquisition=?, kilometrage_actuel=?, statut=?, couleur=?, carburant_type=?,
                        capacite_reservoir=?, consommation_moyenne=?, assurance_numero=?, assurance_echeance=?, notes=?
                    WHERE id=?
                ''', (
                    numero_parc, immatriculation, self.marque_input.text(), self.modele_input.text(),
                    self.annee_input.value(), self.type_combo.currentText(), self.capacite_input.value(),
                    self.chassis_input.text(), self.moteur_input.text(),
                    self.date_acquisition.date().toString("yyyy-MM-dd"),
                    self.valeur_input.value(), self.kilometrage_input.value(), self.statut_combo.currentText(),
                    self.couleur_input.text(), self.carburant_combo.currentText(),
                    self.capacite_reservoir_input.value(), self.consommation_input.value(),
                    self.assurance_numero_input.text(), self.assurance_echeance.date().toString("yyyy-MM-dd"),
                    self.notes_input.toPlainText(), self.vehicle_id
                ))
            
            conn.commit()
            conn.close()
            QMessageBox.information(self, translator.translate('success'), translator.translate('save_success'))
            self.accept()
            
        except Exception as e:
            conn.close()
            QMessageBox.critical(self, translator.translate('error'), f"{translator.translate('save_failed')}: {str(e)}")
