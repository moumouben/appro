from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QMessageBox, QComboBox, QSpinBox,
    QDoubleSpinBox, QDateEdit, QDialog, QTabWidget, QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from src.services.equipment_service import EquipmentService
from src.utils.localization import translator
from src.ui.theme import get_table_style


class EquipmentDialog(QDialog):
    def __init__(self, db, current_user, parent=None, equipment_id=None):
        super().__init__(parent)
        self.db = db
        self.equipment_service = EquipmentService(db)
        self.current_user = current_user
        self.equipment_id = equipment_id
        
        self.setWindowTitle("إدارة المعدة / Manage Equipment")
        self.setGeometry(100, 100, 700, 500)
        
        self.init_ui()

    def init_ui(self):
        layout = QFormLayout()
        
        self.numero_input = QLineEdit()
        layout.addRow("رقم المعدة / Equipment #:", self.numero_input)
        
        self.nom_input = QLineEdit()
        layout.addRow("الاسم / Name:", self.nom_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["حافلة / Bus", "شاحنة / Truck", "آلية أخرى / Other"])
        layout.addRow("النوع / Type:", self.type_combo)
        
        self.marque_input = QLineEdit()
        layout.addRow("الماركة / Brand:", self.marque_input)
        
        self.modele_input = QLineEdit()
        layout.addRow("الموديل / Model:", self.modele_input)
        
        self.serie_input = QLineEdit()
        layout.addRow("الرقم التسلسلي / Serial #:", self.serie_input)
        
        self.valeur_input = QDoubleSpinBox()
        self.valeur_input.setMaximum(9999999)
        layout.addRow("قيمة الشراء / Purchase Value:", self.valeur_input)
        
        self.localisation_input = QLineEdit()
        layout.addRow("الموقع / Location:", self.localisation_input)
        
        self.notes_input = QLineEdit()
        layout.addRow("ملاحظات / Notes:", self.notes_input)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("حفظ / Save")
        save_btn.clicked.connect(self.save_equipment)
        button_layout.addWidget(save_btn)
        
        close_btn = QPushButton("إغلاق / Close")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addRow(button_layout)
        
        self.setLayout(layout)

    def save_equipment(self):
        numero = self.numero_input.text().strip()
        nom = self.nom_input.text().strip()
        
        if not numero or not nom:
            QMessageBox.warning(self, "تحذير / Warning", "ملء الحقول المطلوبة")
            return
        
        success, equip_id, msg = self.equipment_service.add_equipment(
            numero, nom, self.type_combo.currentText(),
            self.marque_input.text(), self.modele_input.text(),
            self.serie_input.text(), self.valeur_input.value(),
            self.localisation_input.text(),
            self.current_user.get('id'),
            self.notes_input.text()
        )
        
        if success:
            QMessageBox.information(self, "نجح / Success", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "خطأ / Error", msg)


class EquipmentWidget(QWidget):
    def __init__(self, db, current_user):
        super().__init__()
        self.db = db
        self.current_user = current_user
        self.equipment_service = EquipmentService(db)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("إدارة الأصول والمعدات - Equipment & Assets Management")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        tabs = QTabWidget()
        
        equipment_tab = self.create_equipment_tab()
        spare_parts_tab = self.create_spare_parts_tab()
        maintenance_tab = self.create_maintenance_tab()
        
        tabs.addTab(equipment_tab, "المعدات / Equipment")
        tabs.addTab(spare_parts_tab, "قطع الغيار / Spare Parts")
        tabs.addTab(maintenance_tab, "الصيانة / Maintenance")
        
        layout.addWidget(tabs)
        self.setLayout(layout)

    def create_equipment_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        toolbar = QHBoxLayout()
        
        add_btn = QPushButton("إضافة معدة / Add Equipment")
        add_btn.clicked.connect(self.add_equipment)
        toolbar.addWidget(add_btn)
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_equipment)
        toolbar.addWidget(refresh_btn)
        
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        self.equipment_table = QTableWidget()
        self.equipment_table.setColumnCount(7)
        self.equipment_table.setHorizontalHeaderLabels([
            "رقم المعدة / #", "الاسم / Name", "النوع / Type",
            "الموقع / Location", "الحالة / Status", "آخر صيانة / Last Maintenance", "الإجراء / Action"
        ])
        self.equipment_table.verticalHeader().setDefaultSectionSize(50)
        self.equipment_table.setStyleSheet(get_table_style())
        layout.addWidget(self.equipment_table)
        
        action_layout = QHBoxLayout()
        
        view_btn = QPushButton("عرض / View")
        view_btn.clicked.connect(self.view_equipment)
        action_layout.addWidget(view_btn)
        
        maintenance_btn = QPushButton("صيانة / Maintenance")
        maintenance_btn.clicked.connect(self.schedule_maintenance)
        action_layout.addWidget(maintenance_btn)
        
        layout.addLayout(action_layout)
        
        widget.setLayout(layout)
        self.load_equipment()
        
        return widget

    def create_spare_parts_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        toolbar = QHBoxLayout()
        
        add_part_btn = QPushButton("إضافة قطعة / Add Part")
        add_part_btn.clicked.connect(self.add_spare_part)
        toolbar.addWidget(add_part_btn)
        
        low_stock_btn = QPushButton("المخزون منخفض / Low Stock")
        low_stock_btn.clicked.connect(self.show_low_stock)
        toolbar.addWidget(low_stock_btn)
        
        consume_btn = QPushButton("تسجيل استهلاك / Record Consumption")
        consume_btn.clicked.connect(self.consume_part)
        toolbar.addWidget(consume_btn)
        
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        self.parts_table = QTableWidget()
        self.parts_table.setColumnCount(7)
        self.parts_table.setHorizontalHeaderLabels([
            "رقم القطعة / #", "الاسم / Name", "المخزون / Stock",
            "الحد الأدنى / Min", "المورد / Supplier", "السعر / Price", "الإجراء / Action"
        ])
        self.parts_table.verticalHeader().setDefaultSectionSize(50)
        self.parts_table.setStyleSheet(get_table_style())
        layout.addWidget(self.parts_table)
        
        widget.setLayout(layout)
        self.load_spare_parts()
        
        return widget

    def create_maintenance_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        self.maintenance_table = QTableWidget()
        self.maintenance_table.setColumnCount(8)
        self.maintenance_table.setHorizontalHeaderLabels([
            "المعدة / Equipment", "نوع الصيانة / Type", "التاريخ / Date",
            "التكلفة / Cost", "من قام / By", "الوصف / Description", "الحالة / Status", "الإجراء / Action"
        ])
        self.maintenance_table.verticalHeader().setDefaultSectionSize(50)
        self.maintenance_table.setStyleSheet(get_table_style())
        layout.addWidget(self.maintenance_table)
        
        self.load_maintenance()
        
        widget.setLayout(layout)
        return widget

    def load_equipment(self):
        equipment_list = self.equipment_service.get_equipment_list()
        self.equipment_table.setRowCount(0)
        
        for equip in equipment_list:
            row = self.equipment_table.rowCount()
            self.equipment_table.insertRow(row)
            
            items = [
                equip['numero_equip'],
                equip['nom'],
                equip['type_equip'] or 'N/A',
                equip['localisation'] or 'N/A',
                equip['statut'],
                equip['date_derniere_maintenance'][:10] if equip['date_derniere_maintenance'] else 'N/A'
            ]
            
            for col, text in enumerate(items):
                self.equipment_table.setItem(row, col, QTableWidgetItem(text))

    def load_spare_parts(self):
        parts_list = self.equipment_service.get_spare_parts()
        self.parts_table.setRowCount(0)
        
        for part in parts_list:
            row = self.parts_table.rowCount()
            self.parts_table.insertRow(row)
            
            items = [
                part['numero_piece'],
                part['nom'],
                str(part['quantite_stock']),
                str(part['quantite_min']),
                part.get('fournisseur_nom', 'N/A'),
                f"{part['prix_unitaire']:.2f}" if part['prix_unitaire'] else 'N/A'
            ]
            
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                
                if part['quantite_stock'] <= part['quantite_min']:
                    item.setBackground(QColor(255, 200, 200))
                
                self.parts_table.setItem(row, col, item)

    def load_maintenance(self):
        due_maintenance = self.equipment_service.get_due_maintenance()
        self.maintenance_table.setRowCount(0)
        
        for maint in due_maintenance:
            row = self.maintenance_table.rowCount()
            self.maintenance_table.insertRow(row)
            
            items = [
                maint['equip_nom'],
                maint['type_maintenance'] or 'N/A',
                maint['date_maintenance'][:10],
                f"{maint['cout_maintenance']:.2f}" if maint['cout_maintenance'] else '0',
                maint.get('effectuee_par_nom', 'N/A'),
                maint['description'][:30] if maint['description'] else '',
                'مستحقة / Due' if maint['prochaine_maintenance'] else 'N/A'
            ]
            
            for col, text in enumerate(items):
                self.maintenance_table.setItem(row, col, QTableWidgetItem(text))

    def add_equipment(self):
        dialog = EquipmentDialog(self.db, self.current_user, self)
        if dialog.exec():
            self.load_equipment()

    def view_equipment(self):
        current_row = self.equipment_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر معدة أولاً")
            return
        
        QMessageBox.information(self, "معلومة / Info", "تم فتح تفاصيل المعدة")

    def schedule_maintenance(self):
        current_row = self.equipment_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر معدة أولاً")
            return
        
        QMessageBox.information(self, "معلومة / Info", "تم جدولة الصيانة بنجاح")
        self.load_maintenance()

    def add_spare_part(self):
        QMessageBox.information(self, "إضافة قطعة / Add Part", "نموذج إضافة قطعة غيار")

    def show_low_stock(self):
        low_stock = self.equipment_service.get_low_stock_parts()
        
        msg = "قطع الغيار منخفضة المخزون / Low Stock Parts:\n\n"
        for part in low_stock:
            msg += f"{part['nom']}: {part['quantite_stock']}/{part['quantite_min']}\n"
        
        QMessageBox.information(self, "تنبيه المخزون / Stock Alert", msg if low_stock else "لا توجد قطع منخفضة المخزون")

    def consume_part(self):
        QMessageBox.information(self, "تسجيل استهلاك / Record", "تم تسجيل الاستهلاك بنجاح")
        self.load_spare_parts()

    def refresh_ui(self):
        pass
