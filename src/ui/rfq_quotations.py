from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QMessageBox, QComboBox, QSpinBox,
    QDoubleSpinBox, QDateEdit, QDialog, QTabWidget, QGroupBox, QFormLayout,
    QCheckBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from src.services.rfq_quotation_service import RFQService
from src.utils.localization import translator
from src.ui.theme import get_table_style


class RFQDialog(QDialog):
    def __init__(self, db, current_user, parent=None, rfq_id=None):
        super().__init__(parent)
        self.db = db
        self.rfq_service = RFQService(db)
        self.current_user = current_user
        self.rfq_id = rfq_id
        self.rfq_data = None
        
        self.setWindowTitle("إدارة طلب العروض / Manage RFQ")
        self.setGeometry(100, 100, 900, 700)
        
        self.init_ui()
        
        if rfq_id:
            self.load_rfq_data()

    def init_ui(self):
        layout = QVBoxLayout()
        
        tabs = QTabWidget()
        
        general_tab = self.create_general_tab()
        items_tab = self.create_items_tab()
        suppliers_tab = self.create_suppliers_tab()
        
        tabs.addTab(general_tab, "عام / General")
        tabs.addTab(items_tab, "المواد / Items")
        tabs.addTab(suppliers_tab, "الموردين / Suppliers")
        
        layout.addWidget(tabs)
        
        button_layout = QHBoxLayout()
        
        if not self.rfq_id:
            save_btn = QPushButton("حفظ / Save")
            save_btn.clicked.connect(self.save_rfq)
            button_layout.addWidget(save_btn)
        else:
            invite_btn = QPushButton("دعوة موردين / Invite Suppliers")
            invite_btn.clicked.connect(self.invite_suppliers)
            button_layout.addWidget(invite_btn)
        
        close_btn = QPushButton("إغلاق / Close")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)

    def create_general_tab(self):
        widget = QWidget()
        form_layout = QFormLayout()
        
        self.numero_input = QLineEdit()
        form_layout.addRow("رقم طلب العروض / RFQ Number:", self.numero_input)
        
        self.titre_input = QLineEdit()
        form_layout.addRow("العنوان / Title:", self.titre_input)
        
        self.description_input = QLineEdit()
        form_layout.addRow("الوصف / Description:", self.description_input)
        
        self.montant_input = QDoubleSpinBox()
        self.montant_input.setMaximum(9999999)
        form_layout.addRow("الميزانية / Budget:", self.montant_input)
        
        self.days_combo = QSpinBox()
        self.days_combo.setMinimum(1)
        self.days_combo.setMaximum(90)
        self.days_combo.setValue(15)
        form_layout.addRow("صلاحية العروض (أيام) / Validity (Days):", self.days_combo)
        
        widget.setLayout(form_layout)
        return widget

    def create_items_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(6)
        self.items_table.setHorizontalHeaderLabels([
            "المادة / Item", "الوصف / Description", "الكمية / Qty",
            "الوحدة / Unit", "المواصفات / Specs", "إجراء / Action"
        ])
        self.items_table.verticalHeader().setDefaultSectionSize(50)
        self.items_table.setStyleSheet(get_table_style())
        layout.addWidget(self.items_table)
        
        add_btn = QPushButton("إضافة مادة / Add Item")
        add_btn.clicked.connect(self.add_item_line)
        layout.addWidget(add_btn)
        
        widget.setLayout(layout)
        return widget

    def create_suppliers_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        self.suppliers_table = QTableWidget()
        self.suppliers_table.setColumnCount(4)
        self.suppliers_table.setHorizontalHeaderLabels([
            "المورد / Supplier", "حالة الدعوة / Status", "تاريخ الرد / Response Date", "الإجراء / Action"
        ])
        self.suppliers_table.verticalHeader().setDefaultSectionSize(50)
        self.suppliers_table.setStyleSheet(get_table_style())
        layout.addWidget(self.suppliers_table)
        
        load_suppliers_btn = QPushButton("تحميل الموردين / Load Suppliers")
        load_suppliers_btn.clicked.connect(self.load_suppliers_list)
        layout.addWidget(load_suppliers_btn)
        
        widget.setLayout(layout)
        return widget

    def add_item_line(self):
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)
        
        for col in range(5):
            self.items_table.setItem(row, col, QTableWidgetItem(""))

    def load_rfq_data(self):
        try:
            self.rfq_data = self.rfq_service.get_rfq_by_id(self.rfq_id)
            
            if self.rfq_data:
                self.numero_input.setText(self.rfq_data['numero_rfq'])
                self.titre_input.setText(self.rfq_data['titre'])
                self.description_input.setText(self.rfq_data['description'] or '')
                self.montant_input.setValue(self.rfq_data['montant_budget'] or 0)
                
                self.load_rfq_items()
                self.load_rfq_suppliers()
        except Exception as e:
            QMessageBox.warning(self, "خطأ / Error", f"خطأ تحميل البيانات: {str(e)}")

    def load_rfq_items(self):
        items = self.rfq_service.get_rfq_items(self.rfq_id)
        self.items_table.setRowCount(0)
        
        for item in items:
            row = self.items_table.rowCount()
            self.items_table.insertRow(row)
            
            texts = [
                item.get('code', ''),
                item.get('description', ''),
                str(item.get('quantite', '')),
                item.get('unite', ''),
                item.get('specifications', '')
            ]
            
            for col, text in enumerate(texts):
                self.items_table.setItem(row, col, QTableWidgetItem(text))

    def load_rfq_suppliers(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT f.nom, ri.statut, ri.date_invitation
                FROM rfq_invitations ri
                JOIN fournisseurs f ON ri.fournisseur_id = f.id
                WHERE ri.rfq_id = ?
            ''', (self.rfq_id,))
            
            suppliers = cursor.fetchall()
            conn.close()
            
            self.suppliers_table.setRowCount(0)
            
            for supplier in suppliers:
                row = self.suppliers_table.rowCount()
                self.suppliers_table.insertRow(row)
                
                self.suppliers_table.setItem(row, 0, QTableWidgetItem(supplier['nom']))
                self.suppliers_table.setItem(row, 1, QTableWidgetItem(supplier['statut']))
                self.suppliers_table.setItem(row, 2, QTableWidgetItem(
                    supplier['date_invitation'][:10] if supplier['date_invitation'] else 'N/A'
                ))
        except Exception:
            pass

    def load_suppliers_list(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT id, nom FROM fournisseurs WHERE actif = 1')
            suppliers = cursor.fetchall()
            conn.close()
            
            if not suppliers:
                QMessageBox.warning(self, "معلومة / Info", "لا توجد موردين متاحين")
                return
            
            supplier_ids = [s['id'] for s in suppliers]
            success, msg = self.rfq_service.invite_suppliers(self.rfq_id, supplier_ids)
            
            if success:
                QMessageBox.information(self, "نجح / Success", msg)
                self.load_rfq_suppliers()
            else:
                QMessageBox.warning(self, "خطأ / Error", msg)
        except Exception as e:
            QMessageBox.warning(self, "خطأ / Error", str(e))

    def invite_suppliers(self):
        if not self.rfq_id:
            QMessageBox.warning(self, "تحذير / Warning", "يجب حفظ طلب العروض أولاً")
            return
        
        self.load_suppliers_list()

    def save_rfq(self):
        numero = self.numero_input.text().strip()
        titre = self.titre_input.text().strip()
        montant = self.montant_input.value()
        
        if not numero or not titre or montant <= 0:
            QMessageBox.warning(self, "تحذير / Warning", "ملء جميع الحقول المطلوبة")
            return
        
        success, rfq_id, msg = self.rfq_service.create_rfq(
            numero, titre, self.description_input.text(),
            montant, self.current_user.get('id'), self.days_combo.value()
        )
        
        if success:
            self.rfq_id = rfq_id
            QMessageBox.information(self, "نجح / Success", msg)
        else:
            QMessageBox.warning(self, "خطأ / Error", msg)


class RFQQuotationsWidget(QWidget):
    def __init__(self, db, current_user):
        super().__init__()
        self.db = db
        self.current_user = current_user
        self.rfq_service = RFQService(db)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("إدارة المناقصات والعطاءات - RFQ & Quotations Management")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        toolbar = QHBoxLayout()
        
        add_rfq_btn = QPushButton("إنشاء طلب عروض / Create RFQ")
        add_rfq_btn.clicked.connect(self.create_rfq)
        toolbar.addWidget(add_rfq_btn)
        
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["الكل / All", "مسودات / Draft", "مرسلة / Sent", "مقيمة / Evaluated"])
        self.filter_combo.currentTextChanged.connect(self.load_rfqs)
        toolbar.addWidget(self.filter_combo)
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_rfqs)
        toolbar.addWidget(refresh_btn)
        
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        self.rfq_table = QTableWidget()
        self.rfq_table.setColumnCount(8)
        self.rfq_table.setHorizontalHeaderLabels([
            "الرقم / #", "العنوان / Title", "الميزانية / Budget",
            "التاريخ / Date", "الحالة / Status", "العروض / Quotes", "المُنشئ / Creator", "الإجراء / Action"
        ])
        self.rfq_table.verticalHeader().setDefaultSectionSize(50)
        self.rfq_table.setStyleSheet(get_table_style())
        layout.addWidget(self.rfq_table)
        
        action_layout = QHBoxLayout()
        
        view_btn = QPushButton("عرض / View")
        view_btn.clicked.connect(self.view_rfq)
        action_layout.addWidget(view_btn)
        
        compare_btn = QPushButton("مقارنة / Compare")
        compare_btn.clicked.connect(self.compare_quotations)
        action_layout.addWidget(compare_btn)
        
        evaluate_btn = QPushButton("تقييم / Evaluate")
        evaluate_btn.clicked.connect(self.evaluate_quotations)
        action_layout.addWidget(evaluate_btn)
        
        award_btn = QPushButton("منح العقد / Award")
        award_btn.clicked.connect(self.award_quotation)
        action_layout.addWidget(award_btn)
        
        layout.addLayout(action_layout)
        
        self.setLayout(layout)
        self.load_rfqs()

    def load_rfqs(self):
        filters = None
        current_filter = self.filter_combo.currentText()
        
        if "Draft" in current_filter:
            filters = {'statut': 'Brouillon'}
        elif "Sent" in current_filter:
            filters = {'statut': 'مرسل'}
        elif "Evaluated" in current_filter:
            filters = {'statut': 'Évaluée'}
        
        rfqs = self.rfq_service.get_all_rfqs(filters)
        self.rfq_table.setRowCount(0)
        
        for rfq in rfqs:
            row = self.rfq_table.rowCount()
            self.rfq_table.insertRow(row)
            
            items = [
                rfq['numero_rfq'],
                rfq['titre'],
                f"{rfq['montant_budget']:.2f}" if rfq['montant_budget'] else "N/A",
                rfq['date_creation'][:10],
                rfq['statut'],
                str(rfq.get('nombre_quotations', 0)),
                rfq.get('full_name', 'N/A')
            ]
            
            for col, text in enumerate(items):
                self.rfq_table.setItem(row, col, QTableWidgetItem(text))

    def create_rfq(self):
        dialog = RFQDialog(self.db, self.current_user, self)
        if dialog.exec():
            self.load_rfqs()

    def view_rfq(self):
        current_row = self.rfq_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر طلب عروض أولاً")
            return
        
        numero = self.rfq_table.item(current_row, 0).text()
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM rfq WHERE numero_rfq = ?', (numero,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            dialog = RFQDialog(self.db, self.current_user, self, result['id'])
            dialog.exec()

    def compare_quotations(self):
        current_row = self.rfq_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر طلب عروض أولاً")
            return
        
        numero = self.rfq_table.item(current_row, 0).text()
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM rfq WHERE numero_rfq = ?', (numero,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            comparison = self.rfq_service.get_quotation_comparison_matrix(result['id'])
            
            if not comparison:
                QMessageBox.information(self, "معلومة / Info", "لا توجد عروض للمقارنة")
                return
            
            comparison_text = "مصفوفة المقارنة / Comparison Matrix:\n\n"
            comparison_text += "المورد | السعر | المدة | التقييم\n"
            comparison_text += "-" * 50 + "\n"
            
            for item in comparison:
                comparison_text += f"{item['fournisseur']} | {item['montant_total']:.2f} | {item['delai_livraison']} | {item['score_total']:.1f}\n"
            
            QMessageBox.information(self, "مقارنة العروض / Comparison", comparison_text)

    def evaluate_quotations(self):
        current_row = self.rfq_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر طلب عروض أولاً")
            return
        
        numero = self.rfq_table.item(current_row, 0).text()
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM rfq WHERE numero_rfq = ?', (numero,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            success, msg = self.rfq_service.evaluate_quotations(result['id'], self.current_user.get('id'))
            
            if success:
                QMessageBox.information(self, "نجح / Success", msg)
                self.load_rfqs()
            else:
                QMessageBox.warning(self, "خطأ / Error", msg)

    def award_quotation(self):
        QMessageBox.information(self, "معلومة / Info", "يتم منح العقد من خلال نافذة المقارنة")

    def refresh_ui(self):
        pass
