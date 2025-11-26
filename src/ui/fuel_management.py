from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QLineEdit, QDialog, QFormLayout,
    QMessageBox, QComboBox, QDateEdit, QDoubleSpinBox, QTextEdit, QCheckBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from src.database.db import Database
from src.utils.localization import translator
from datetime import datetime

class FuelManagementWidget(QWidget):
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
        self.add_btn.clicked.connect(self.add_fuel)
        btn_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton()
        self.edit_btn.setObjectName("editBtn")
        self.edit_btn.clicked.connect(self.edit_fuel)
        btn_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton()
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.delete_fuel)
        btn_layout.addWidget(self.delete_btn)
        
        self.refresh_btn = QPushButton()
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(self.refresh_btn)
        
        self.stats_btn = QPushButton()
        self.stats_btn.setObjectName("refreshBtn")
        self.stats_btn.clicked.connect(self.show_statistics)
        btn_layout.addWidget(self.stats_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        filter_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self.filter_data)
        filter_layout.addWidget(self.search_input)
        
        self.vehicle_label = QLabel()
        filter_layout.addWidget(self.vehicle_label)
        self.vehicle_filter = QComboBox()
        self.load_vehicles_filter()
        self.vehicle_filter.currentIndexChanged.connect(self.filter_data)
        filter_layout.addWidget(self.vehicle_filter)
        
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
            self.title.setText("⛽ إدارة الوقود")
            self.add_btn.setText("➕ إضافة تزويد")
            self.edit_btn.setText("✏️ تعديل")
            self.delete_btn.setText("❌ حذف")
            self.refresh_btn.setText("🔄 تحديث")
            self.stats_btn.setText("📊 إحصائيات")
            self.search_input.setPlaceholderText("🔍 بحث...")
            self.vehicle_label.setText("الحافلة:")
            self.table.setHorizontalHeaderLabels([
                "ID", "التاريخ", "الحافلة", "الإمتياز", "الكمية (L)", "السعر/L",
                "المجموع", "الكلم", "الاستهلاك", "المحطة", "ملاحظات"
            ])
        elif lang == 'FR':
            self.title.setText("⛽ Gestion du Carburant")
            self.add_btn.setText("➕ Ajouter Ravitaillement")
            self.edit_btn.setText("✏️ Modifier")
            self.delete_btn.setText("❌ Supprimer")
            self.refresh_btn.setText("🔄 Actualiser")
            self.stats_btn.setText("📊 Statistiques")
            self.search_input.setPlaceholderText("🔍 Rechercher...")
            self.vehicle_label.setText("Véhicule:")
            self.table.setHorizontalHeaderLabels([
                "ID", "Date", "Véhicule", "Immatriculation", "Quantité (L)", "Prix/L",
                "Total", "Kilométrage", "Consommation", "Station", "Notes"
            ])
        else:
            self.title.setText("⛽ Fuel Management")
            self.add_btn.setText("➕ Add Refueling")
            self.edit_btn.setText("✏️ Edit")
            self.delete_btn.setText("❌ Delete")
            self.refresh_btn.setText("🔄 Refresh")
            self.stats_btn.setText("📊 Statistics")
            self.search_input.setPlaceholderText("🔍 Search...")
            self.vehicle_label.setText("Vehicle:")
            self.table.setHorizontalHeaderLabels([
                "ID", "Date", "Vehicle", "Registration", "Quantity (L)", "Price/L",
                "Total", "Mileage", "Consumption", "Station", "Notes"
            ])
        
        self.load_vehicles_filter()
    
    def load_vehicles_filter(self):
        self.vehicle_filter.clear()
        
        lang = translator.get_language_code()
        if lang == 'AR':
            self.vehicle_filter.addItem("الكل", None)
        elif lang == 'FR':
            self.vehicle_filter.addItem("Tous", None)
        else:
            self.vehicle_filter.addItem("All", None)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, numero_parc, immatriculation
            FROM vehicules
            WHERE actif = 1
            ORDER BY numero_parc
        ''')
        
        for row in cursor.fetchall():
            self.vehicle_filter.addItem(f"{row['numero_parc']} ({row['immatriculation']})", row['id'])
        
        conn.close()
    
    def load_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.id, c.date_ravitaillement, v.numero_parc, v.immatriculation,
                   c.quantite_litres, c.prix_unitaire, c.montant_total,
                   c.kilometrage, c.consommation_calculee, c.station_service, c.notes
            FROM carburant c
            JOIN vehicules v ON c.vehicule_id = v.id
            ORDER BY c.date_ravitaillement DESC
        ''')
        
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                if j == 1 and value:
                    text = value.split()[0]
                elif j in [4, 5, 6, 8]:
                    text = f"{float(value):.2f}" if value else "0.00"
                else:
                    text = str(value) if value is not None else ""
                
                item = QTableWidgetItem(text)
                if j == 0:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(i, j, item)
        
        conn.close()
        self.table.resizeColumnsToContents()
    
    def filter_data(self):
        search_text = self.search_input.text().lower()
        vehicle_id = self.vehicle_filter.currentData()
        
        for i in range(self.table.rowCount()):
            show_row = True
            
            if search_text:
                match = False
                for j in range(self.table.columnCount()):
                    item = self.table.item(i, j)
                    if item and search_text in item.text().lower():
                        match = True
                        break
                show_row = show_row and match
            
            self.table.setRowHidden(i, not show_row)
    
    def add_fuel(self):
        dialog = FuelDialog(self.db, self)
        if dialog.exec():
            self.load_data()
    
    def edit_fuel(self):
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
        
        fuel_id = int(self.table.item(current_row, 0).text())
        dialog = FuelDialog(self.db, self, fuel_id)
        if dialog.exec():
            self.load_data()
    
    def delete_fuel(self):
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
        
        fuel_id = int(self.table.item(current_row, 0).text())
        
        lang = translator.get_language_code()
        if lang == 'AR':
            title, msg = "تأكيد الحذف", "هل أنت متأكد من حذف سجل التزويد؟"
        elif lang == 'FR':
            title, msg = "Confirmer la suppression", "Êtes-vous sûr de vouloir supprimer cet enregistrement de ravitaillement?"
        else:
            title, msg = "Confirm Delete", "Are you sure you want to delete this refueling record?"
        
        reply = QMessageBox.question(
            self, title, msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM carburant WHERE id = ?", (fuel_id,))
            conn.commit()
            conn.close()
            self.load_data()
    
    def show_statistics(self):
        dialog = FuelStatisticsDialog(self.db, self)
        dialog.exec()


class FuelDialog(QDialog):
    def __init__(self, db, parent=None, fuel_id=None):
        super().__init__(parent)
        self.db = db
        self.fuel_id = fuel_id
        self.setMinimumWidth(500)
        self.init_ui()
        self.set_window_title()
        
        if fuel_id:
            self.load_fuel_data()
        else:
            self.calculate_consumption()
    
    def set_window_title(self):
        lang = translator.get_language_code()
        if lang == 'AR':
            self.setWindowTitle("إضافة تزويد وقود" if self.fuel_id is None else "تعديل تزويد وقود")
        elif lang == 'FR':
            self.setWindowTitle("Ajouter Ravitaillement" if self.fuel_id is None else "Modifier Ravitaillement")
        else:
            self.setWindowTitle("Add Refueling" if self.fuel_id is None else "Edit Refueling")
    
    def init_ui(self):
        self.layout = QFormLayout()
        
        self.vehicle_label = QLabel()
        self.vehicle_combo = QComboBox()
        self.load_vehicles()
        self.vehicle_combo.currentIndexChanged.connect(self.on_vehicle_changed)
        self.layout.addRow(self.vehicle_label, self.vehicle_combo)
        
        self.date_label = QLabel()
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.layout.addRow(self.date_label, self.date_input)
        
        self.quantite_label = QLabel()
        self.quantite_input = QDoubleSpinBox()
        self.quantite_input.setRange(0, 1000)
        self.quantite_input.setDecimals(2)
        self.quantite_input.setSuffix(" L")
        self.quantite_input.valueChanged.connect(self.calculate_total)
        self.layout.addRow(self.quantite_label, self.quantite_input)
        
        self.prix_label = QLabel()
        self.prix_unitaire_input = QDoubleSpinBox()
        self.prix_unitaire_input.setRange(0, 1000)
        self.prix_unitaire_input.setDecimals(2)
        self.prix_unitaire_input.setSuffix(" DZD")
        self.prix_unitaire_input.valueChanged.connect(self.calculate_total)
        self.layout.addRow(self.prix_label, self.prix_unitaire_input)
        
        self.montant_title = QLabel()
        self.montant_label = QLabel("0.00 DZD")
        self.montant_label.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        self.layout.addRow(self.montant_title, self.montant_label)
        
        self.km_label = QLabel()
        self.kilometrage_input = QDoubleSpinBox()
        self.kilometrage_input.setRange(0, 9999999)
        self.kilometrage_input.setDecimals(0)
        self.kilometrage_input.setSuffix(" km")
        self.kilometrage_input.valueChanged.connect(self.calculate_consumption)
        self.layout.addRow(self.km_label, self.kilometrage_input)
        
        self.plein_checkbox = QCheckBox()
        self.plein_checkbox.stateChanged.connect(self.calculate_consumption)
        self.layout.addRow("", self.plein_checkbox)
        
        self.consommation_title = QLabel()
        self.consommation_label = QLabel("-- L/100km")
        self.consommation_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        self.consommation_label.setStyleSheet("color: #0078d4;")
        self.layout.addRow(self.consommation_title, self.consommation_label)
        
        self.fuel_type_label = QLabel()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Diesel", "Essence", "GPL"])
        self.layout.addRow(self.fuel_type_label, self.type_combo)
        
        self.station_label = QLabel()
        self.station_input = QLineEdit()
        self.layout.addRow(self.station_label, self.station_input)
        
        self.bon_label = QLabel()
        self.bon_input = QLineEdit()
        self.layout.addRow(self.bon_label, self.bon_input)
        
        self.notes_label = QLabel()
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(60)
        self.layout.addRow(self.notes_label, self.notes_input)
        
        btn_layout = QHBoxLayout()
        
        self.save_btn = QPushButton()
        self.save_btn.setObjectName("addBtn")
        self.save_btn.clicked.connect(self.save)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton()
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        self.layout.addRow(btn_layout)
        self.setLayout(self.layout)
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
    
    def on_vehicle_changed(self):
        data = self.vehicle_combo.currentData()
        if data and self.fuel_id is None:
            vehicle_id, km = data
            self.kilometrage_input.setValue(km if km else 0)
    
    def calculate_total(self):
        total = self.quantite_input.value() * self.prix_unitaire_input.value()
        self.montant_label.setText(f"{total:.2f} DZD")
    
    def refresh_dialog_ui(self):
        lang = translator.get_language_code()
        
        if lang == 'AR':
            self.vehicle_label.setText("الحافلة:")
            self.date_label.setText("التاريخ:")
            self.quantite_label.setText("الكمية (لتر):")
            self.prix_label.setText("السعر للتر:")
            self.montant_title.setText("المجموع:")
            self.km_label.setText("الكيلومتراج:")
            self.plein_checkbox.setText("تعبئة كاملة")
            self.consommation_title.setText("الاستهلاك المحسوب:")
            self.fuel_type_label.setText("نوع الوقود:")
            self.station_label.setText("المحطة:")
            self.bon_label.setText("رقم السند:")
            self.notes_label.setText("ملاحظات:")
            self.save_btn.setText("💾 حفظ")
            self.cancel_btn.setText("❌ إلغاء")
        elif lang == 'FR':
            self.vehicle_label.setText("Véhicule:")
            self.date_label.setText("Date:")
            self.quantite_label.setText("Quantité (L):")
            self.prix_label.setText("Prix/L:")
            self.montant_title.setText("Total:")
            self.km_label.setText("Kilométrage:")
            self.plein_checkbox.setText("Plein complet")
            self.consommation_title.setText("Consommation:")
            self.fuel_type_label.setText("Type de carburant:")
            self.station_label.setText("Station:")
            self.bon_label.setText("N° de bon:")
            self.notes_label.setText("Notes:")
            self.save_btn.setText("💾 Enregistrer")
            self.cancel_btn.setText("❌ Annuler")
        else:
            self.vehicle_label.setText("Vehicle:")
            self.date_label.setText("Date:")
            self.quantite_label.setText("Quantity (L):")
            self.prix_label.setText("Price/L:")
            self.montant_title.setText("Total:")
            self.km_label.setText("Mileage:")
            self.plein_checkbox.setText("Full tank")
            self.consommation_title.setText("Consumption:")
            self.fuel_type_label.setText("Fuel type:")
            self.station_label.setText("Station:")
            self.bon_label.setText("Receipt No:")
            self.notes_label.setText("Notes:")
            self.save_btn.setText("💾 Save")
            self.cancel_btn.setText("❌ Cancel")
    
    def calculate_consumption(self):
        lang = translator.get_language_code()
        if not self.plein_checkbox.isChecked():
            if lang == 'AR':
                self.consommation_label.setText("-- L/100km (تعبئة غير كاملة)")
            elif lang == 'FR':
                self.consommation_label.setText("-- L/100km (Plein partiel)")
            else:
                self.consommation_label.setText("-- L/100km (Partial fill)")
            return
        
        vehicle_data = self.vehicle_combo.currentData()
        if not vehicle_data:
            return
        
        vehicle_id = vehicle_data[0]
        current_km = self.kilometrage_input.value()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT kilometrage, quantite_litres
            FROM carburant
            WHERE vehicule_id = ? AND plein = 1 AND kilometrage < ?
            ORDER BY date_ravitaillement DESC
            LIMIT 1
        ''', (vehicle_id, current_km))
        
        row = cursor.fetchone()
        conn.close()
        
        if row and row['kilometrage']:
            km_parcourus = current_km - row['kilometrage']
            if km_parcourus > 0:
                litres = self.quantite_input.value()
                consommation = (litres / km_parcourus) * 100
                self.consommation_label.setText(f"{consommation:.2f} L/100km")
                self.consommation_label.setStyleSheet(
                    "color: #00C853;" if consommation < 30 else
                    "color: #FFA000;" if consommation < 40 else
                    "color: #FF5252;"
                )
            else:
                self.consommation_label.setText("-- L/100km (كلم غير صحيح)")
        else:
            self.consommation_label.setText("-- L/100km (لا توجد بيانات سابقة)")
    
    def load_fuel_data(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM carburant WHERE id = ?", (self.fuel_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            for i in range(self.vehicle_combo.count()):
                if self.vehicle_combo.itemData(i)[0] == row['vehicule_id']:
                    self.vehicle_combo.setCurrentIndex(i)
                    break
            
            if row['date_ravitaillement']:
                date = QDate.fromString(row['date_ravitaillement'].split()[0], "yyyy-MM-dd")
                self.date_input.setDate(date)
            
            self.quantite_input.setValue(row['quantite_litres'] or 0)
            self.prix_unitaire_input.setValue(row['prix_unitaire'] or 0)
            self.kilometrage_input.setValue(row['kilometrage'] or 0)
            self.plein_checkbox.setChecked(row['plein'] == 1)
            self.type_combo.setCurrentText(row['type_carburant'] or "Diesel")
            self.station_input.setText(row['station_service'] or "")
            self.bon_input.setText(row['bon_reference'] or "")
            self.notes_input.setText(row['notes'] or "")
    
    def save(self):
        vehicle_data = self.vehicle_combo.currentData()
        if not vehicle_data:
            QMessageBox.warning(self, "خطأ", "الرجاء اختيار حافلة")
            return
        
        vehicle_id = vehicle_data[0]
        quantite = self.quantite_input.value()
        
        if quantite <= 0:
            QMessageBox.warning(self, "خطأ", "الرجاء إدخال كمية الوقود")
            return
        
        consommation = None
        if "L/100km" in self.consommation_label.text():
            try:
                consommation = float(self.consommation_label.text().split()[0])
            except:
                pass
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            montant_total = self.quantite_input.value() * self.prix_unitaire_input.value()
            
            if self.fuel_id is None:
                cursor.execute('''
                    INSERT INTO carburant (
                        vehicule_id, date_ravitaillement, quantite_litres, prix_unitaire,
                        montant_total, kilometrage, type_carburant, station_service,
                        bon_reference, plein, consommation_calculee, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    vehicle_id, self.date_input.date().toString("yyyy-MM-dd"),
                    quantite, self.prix_unitaire_input.value(), montant_total,
                    self.kilometrage_input.value(), self.type_combo.currentText(),
                    self.station_input.text(), self.bon_input.text(),
                    1 if self.plein_checkbox.isChecked() else 0,
                    consommation, self.notes_input.toPlainText()
                ))
                
                cursor.execute('''
                    UPDATE vehicules SET kilometrage_actuel = ?
                    WHERE id = ?
                ''', (self.kilometrage_input.value(), vehicle_id))
            else:
                cursor.execute('''
                    UPDATE carburant SET
                        vehicule_id=?, date_ravitaillement=?, quantite_litres=?, prix_unitaire=?,
                        montant_total=?, kilometrage=?, type_carburant=?, station_service=?,
                        bon_reference=?, plein=?, consommation_calculee=?, notes=?
                    WHERE id=?
                ''', (
                    vehicle_id, self.date_input.date().toString("yyyy-MM-dd"),
                    quantite, self.prix_unitaire_input.value(), montant_total,
                    self.kilometrage_input.value(), self.type_combo.currentText(),
                    self.station_input.text(), self.bon_input.text(),
                    1 if self.plein_checkbox.isChecked() else 0,
                    consommation, self.notes_input.toPlainText(), self.fuel_id
                ))
            
            conn.commit()
            conn.close()
            QMessageBox.information(self, "نجاح", "تم حفظ البيانات بنجاح")
            self.accept()
            
        except Exception as e:
            conn.close()
            QMessageBox.critical(self, "خطأ", f"فشل الحفظ: {str(e)}")


class FuelStatisticsDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("إحصائيات الوقود")
        self.setMinimumSize(600, 400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("📊 إحصائيات استهلاك الوقود")
        title.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                v.numero_parc,
                v.immatriculation,
                COUNT(c.id) as nombre_ravitaillements,
                SUM(c.quantite_litres) as total_litres,
                SUM(c.montant_total) as total_cout,
                AVG(c.consommation_calculee) as consommation_moyenne,
                MAX(c.date_ravitaillement) as derniere_date
            FROM vehicules v
            LEFT JOIN carburant c ON v.id = c.vehicule_id
            WHERE v.actif = 1
            GROUP BY v.id
            ORDER BY total_litres DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels([
            "الحافلة", "الإمتياز", "عدد التزويدات", "إجمالي اللترات",
            "إجمالي التكلفة", "الاستهلاك المتوسط", "آخر تزويد"
        ])
        table.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            table.setItem(i, 0, QTableWidgetItem(row['numero_parc'] or ""))
            table.setItem(i, 1, QTableWidgetItem(row['immatriculation'] or ""))
            table.setItem(i, 2, QTableWidgetItem(str(row['nombre_ravitaillements'] or 0)))
            table.setItem(i, 3, QTableWidgetItem(f"{row['total_litres'] or 0:.2f} L"))
            table.setItem(i, 4, QTableWidgetItem(f"{row['total_cout'] or 0:.2f} DZD"))
            
            if row['consommation_moyenne']:
                table.setItem(i, 5, QTableWidgetItem(f"{row['consommation_moyenne']:.2f} L/100km"))
            else:
                table.setItem(i, 5, QTableWidgetItem("--"))
            
            if row['derniere_date']:
                table.setItem(i, 6, QTableWidgetItem(row['derniere_date'].split()[0]))
            else:
                table.setItem(i, 6, QTableWidgetItem("--"))
        
        table.resizeColumnsToContents()
        layout.addWidget(table)
        
        close_btn = QPushButton("إغلاق")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
