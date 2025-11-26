from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QMessageBox, QComboBox, QSpinBox,
    QDoubleSpinBox, QDateEdit, QDialog, QTabWidget, QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from src.services.invoice_service import InvoiceService
from src.utils.localization import translator
from src.ui.theme import get_table_style


class InvoiceDialog(QDialog):
    def __init__(self, db, parent=None, invoice_id=None):
        super().__init__(parent)
        self.db = db
        self.invoice_service = InvoiceService(db)
        self.invoice_id = invoice_id
        self.invoice_data = None
        
        self.setWindowTitle("إدارة الفاتورة / Manage Invoice")
        self.setGeometry(100, 100, 800, 600)
        
        self.init_ui()
        
        if invoice_id:
            self.load_invoice_data()

    def init_ui(self):
        layout = QVBoxLayout()
        
        tabs = QTabWidget()
        
        general_tab = self.create_general_tab()
        details_tab = self.create_details_tab()
        matching_tab = self.create_matching_tab()
        payment_tab = self.create_payment_tab()
        
        tabs.addTab(general_tab, "عام / General")
        tabs.addTab(details_tab, "التفاصيل / Details")
        tabs.addTab(matching_tab, "المطابقة / Matching")
        tabs.addTab(payment_tab, "الدفع / Payment")
        
        layout.addWidget(tabs)
        
        button_layout = QHBoxLayout()
        
        if not self.invoice_id:
            save_btn = QPushButton("حفظ / Save")
            save_btn.clicked.connect(self.save_invoice)
            button_layout.addWidget(save_btn)
        
        close_btn = QPushButton("إغلاق / Close")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)

    def create_general_tab(self):
        widget = QWidget()
        form_layout = QFormLayout()
        
        self.numero_input = QLineEdit()
        form_layout.addRow("رقم الفاتورة / Invoice Number:", self.numero_input)
        
        self.fournisseur_combo = QComboBox()
        self.load_suppliers()
        form_layout.addRow("المورد / Supplier:", self.fournisseur_combo)
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        form_layout.addRow("تاريخ الفاتورة / Invoice Date:", self.date_input)
        
        self.montant_input = QDoubleSpinBox()
        self.montant_input.setMaximum(9999999)
        form_layout.addRow("المبلغ الإجمالي / Total Amount:", self.montant_input)
        
        self.devise_combo = QComboBox()
        self.devise_combo.addItems(['DZD', 'USD', 'EUR', 'GBP'])
        form_layout.addRow("العملة / Currency:", self.devise_combo)
        
        self.description_input = QLineEdit()
        form_layout.addRow("الوصف / Description:", self.description_input)
        
        self.po_combo = QComboBox()
        self.load_purchase_orders()
        form_layout.addRow("أمر الشراء / Purchase Order:", self.po_combo)
        
        widget.setLayout(form_layout)
        return widget

    def create_details_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        self.details_table = QTableWidget()
        self.details_table.setColumnCount(6)
        self.details_table.setHorizontalHeaderLabels([
            "المادة / Article", "الوصف / Description", "الكمية / Qty",
            "السعر / Price", "المبلغ / Amount", "إجراء / Action"
        ])
        self.details_table.verticalHeader().setDefaultSectionSize(50)
        self.details_table.setStyleSheet(get_table_style())
        layout.addWidget(self.details_table)
        
        add_btn = QPushButton("إضافة سطر / Add Line")
        add_btn.clicked.connect(self.add_detail_line)
        layout.addWidget(add_btn)
        
        widget.setLayout(layout)
        return widget

    def create_matching_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("المطابقة الثلاثية: PO ↔ GRN ↔ Invoice")
        info_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        layout.addWidget(info_label)
        
        self.matching_table = QTableWidget()
        self.matching_table.setColumnCount(6)
        self.matching_table.setHorizontalHeaderLabels([
            "الحقل / Field", "PO", "GRN", "الفاتورة / Invoice", "الاختلاف / Variance", "الحالة / Status"
        ])
        self.matching_table.verticalHeader().setDefaultSectionSize(50)
        self.matching_table.setStyleSheet(get_table_style())
        layout.addWidget(self.matching_table)
        
        match_btn = QPushButton("تنفيذ المطابقة / Perform Matching")
        match_btn.clicked.connect(self.perform_matching)
        layout.addWidget(match_btn)
        
        widget.setLayout(layout)
        return widget

    def create_payment_tab(self):
        widget = QWidget()
        form_layout = QFormLayout()
        
        self.payment_status_label = QLabel("الحالة: --")
        form_layout.addRow("حالة الدفع / Payment Status:", self.payment_status_label)
        
        self.payment_amount = QDoubleSpinBox()
        self.payment_amount.setMaximum(9999999)
        form_layout.addRow("مبلغ الدفع / Payment Amount:", self.payment_amount)
        
        self.payment_method = QComboBox()
        self.payment_method.addItems(["الشيك / Cheque", "التحويل البنكي / Transfer", "النقد / Cash"])
        form_layout.addRow("طريقة الدفع / Payment Method:", self.payment_method)
        
        self.payment_reference = QLineEdit()
        form_layout.addRow("مرجع الدفع / Payment Reference:", self.payment_reference)
        
        self.payment_date = QDateEdit()
        self.payment_date.setDate(QDate.currentDate())
        form_layout.addRow("تاريخ الدفع / Payment Date:", self.payment_date)
        
        create_payment_btn = QPushButton("إنشاء عملية دفع / Create Payment")
        create_payment_btn.clicked.connect(self.create_payment)
        form_layout.addRow(create_payment_btn)
        
        widget.setLayout(form_layout)
        return widget

    def load_suppliers(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT id, nom FROM fournisseurs ORDER BY nom')
            suppliers = cursor.fetchall()
            conn.close()
            
            self.fournisseur_combo.addItem("-- اختر مورد / Select Supplier --", -1)
            for supplier in suppliers:
                self.fournisseur_combo.addItem(supplier['nom'], supplier['id'])
        except Exception:
            pass

    def load_purchase_orders(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT id, id as label FROM bons_commande WHERE statut != "Annulé" ORDER BY date_commande DESC LIMIT 50')
            orders = cursor.fetchall()
            conn.close()
            
            self.po_combo.addItem("-- بدون / None --", -1)
            for order in orders:
                self.po_combo.addItem(f"PO #{order['id']}", order['id'])
        except Exception:
            pass

    def load_invoice_data(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM invoices WHERE id = ?', (self.invoice_id,))
            invoice = cursor.fetchone()
            conn.close()
            
            if invoice:
                self.invoice_data = invoice
                self.numero_input.setText(invoice['numero_facture'])
                self.montant_input.setValue(invoice['montant_total'])
                self.devise_combo.setCurrentText(invoice['devise'])
                self.description_input.setText(invoice['description'] or '')
                
                self.load_invoice_details()
        except Exception as e:
            QMessageBox.warning(self, "خطأ / Error", f"خطأ تحميل البيانات: {str(e)}")

    def load_invoice_details(self):
        details = self.invoice_service.get_invoice_details(self.invoice_id)
        self.details_table.setRowCount(0)
        
        for detail in details:
            row = self.details_table.rowCount()
            self.details_table.insertRow(row)
            
            items = [
                str(detail.get('code', '')),
                detail.get('description', ''),
                str(detail.get('quantite', '')),
                f"{detail.get('prix_unitaire', 0):.2f}",
                f"{detail.get('montant', 0):.2f}"
            ]
            
            for col, text in enumerate(items):
                self.details_table.setItem(row, col, QTableWidgetItem(text))

    def add_detail_line(self):
        row = self.details_table.rowCount()
        self.details_table.insertRow(row)
        
        for col in range(5):
            self.details_table.setItem(row, col, QTableWidgetItem(""))

    def perform_matching(self):
        if not self.invoice_id:
            QMessageBox.warning(self, "تحذير / Warning", "يجب حفظ الفاتورة أولاً")
            return
        
        po_id = self.po_combo.currentData()
        success, msg = self.invoice_service.three_way_match(self.invoice_id, po_id)
        
        if success:
            QMessageBox.information(self, "نجح / Success", msg)
        else:
            QMessageBox.warning(self, "خطأ / Error", msg)

    def create_payment(self):
        if not self.invoice_id:
            QMessageBox.warning(self, "تحذير / Warning", "يجب حفظ الفاتورة أولاً")
            return
        
        success, payment_id, msg = self.invoice_service.create_payment(
            self.invoice_id,
            self.payment_amount.value(),
            self.payment_method.currentText()
        )
        
        if success:
            QMessageBox.information(self, "نجح / Success", msg)
        else:
            QMessageBox.warning(self, "خطأ / Error", msg)

    def save_invoice(self):
        numero = self.numero_input.text().strip()
        fournisseur_id = self.fournisseur_combo.currentData()
        montant = self.montant_input.value()
        devise = self.devise_combo.currentText()
        
        if not numero or fournisseur_id == -1 or montant <= 0:
            QMessageBox.warning(self, "تحذير / Warning", "ملء جميع الحقول المطلوبة")
            return
        
        success, invoice_id, msg = self.invoice_service.add_invoice(
            numero, fournisseur_id, self.date_input.date().toString('yyyy-MM-dd'),
            montant, devise, self.description_input.text()
        )
        
        if success:
            self.invoice_id = invoice_id
            QMessageBox.information(self, "نجح / Success", msg)
        else:
            QMessageBox.warning(self, "خطأ / Error", msg)


class InvoicesWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.invoice_service = InvoiceService(db)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("إدارة الفواتير والدفع - Invoice & Payment Management")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        toolbar = QHBoxLayout()
        
        add_btn = QPushButton("إضافة فاتورة / Add Invoice")
        add_btn.clicked.connect(self.add_invoice)
        toolbar.addWidget(add_btn)
        
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["الكل / All", "مستحقة / Pending", "مدفوعة / Paid"])
        self.filter_combo.currentTextChanged.connect(self.load_invoices)
        toolbar.addWidget(self.filter_combo)
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_invoices)
        toolbar.addWidget(refresh_btn)
        
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        self.invoices_table = QTableWidget()
        self.invoices_table.setColumnCount(8)
        self.invoices_table.setHorizontalHeaderLabels([
            "رقم الفاتورة / Invoice #",
            "المورد / Supplier",
            "التاريخ / Date",
            "المبلغ / Amount",
            "العملة / Currency",
            "الحالة / Status",
            "التاريخ المستحق / Due Date",
            "الإجراء / Action"
        ])
        self.invoices_table.verticalHeader().setDefaultSectionSize(50)
        self.invoices_table.setStyleSheet(get_table_style())
        layout.addWidget(self.invoices_table)
        
        action_layout = QHBoxLayout()
        
        view_btn = QPushButton("عرض / View")
        view_btn.clicked.connect(self.view_invoice)
        action_layout.addWidget(view_btn)
        
        pay_btn = QPushButton("دفع / Pay")
        pay_btn.clicked.connect(self.pay_invoice)
        action_layout.addWidget(pay_btn)
        
        delete_btn = QPushButton("حذف / Delete")
        delete_btn.setStyleSheet("background-color: #ef4444; color: white;")
        delete_btn.clicked.connect(self.delete_invoice)
        action_layout.addWidget(delete_btn)
        
        layout.addLayout(action_layout)
        
        self.setLayout(layout)
        self.load_invoices()

    def load_invoices(self):
        filters = None
        if self.filter_combo.currentText() != "الكل / All":
            filters = {'statut': 'Reçue' if 'Pending' in self.filter_combo.currentText() else 'Payée'}
        
        invoices = self.invoice_service.get_invoices(filters)
        self.invoices_table.setRowCount(0)
        
        for invoice in invoices:
            row = self.invoices_table.rowCount()
            self.invoices_table.insertRow(row)
            
            items = [
                invoice['numero_facture'],
                invoice['fournisseur'],
                invoice['date_facture'][:10],
                f"{invoice['montant_total']:.2f}",
                invoice['devise'],
                invoice['statut'],
                invoice['date_echeance'][:10] if invoice['date_echeance'] else "N/A"
            ]
            
            for col, text in enumerate(items):
                self.invoices_table.setItem(row, col, QTableWidgetItem(text))

    def add_invoice(self):
        dialog = InvoiceDialog(self.db, self)
        if dialog.exec():
            self.load_invoices()

    def view_invoice(self):
        current_row = self.invoices_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر فاتورة أولاً")
            return
        
        numero = self.invoices_table.item(current_row, 0).text()
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM invoices WHERE numero_facture = ?', (numero,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            dialog = InvoiceDialog(self.db, self, result['id'])
            dialog.exec()

    def pay_invoice(self):
        current_row = self.invoices_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر فاتورة أولاً")
            return
        
        QMessageBox.information(self, "معلومة / Info", "تم فتح نموذج الدفع في تفاصيل الفاتورة")

    def delete_invoice(self):
        current_row = self.invoices_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر فاتورة أولاً")
            return
        
        reply = QMessageBox.question(self, "تأكيد / Confirm", "هل تريد حذف الفاتورة؟")
        if reply == QMessageBox.StandardButton.Yes:
            numero = self.invoices_table.item(current_row, 0).text()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM invoices WHERE numero_facture = ?', (numero,))
            conn.commit()
            conn.close()
            
            self.load_invoices()
            QMessageBox.information(self, "نجح / Success", "تم حذف الفاتورة بنجاح")

    def refresh_ui(self):
        pass
