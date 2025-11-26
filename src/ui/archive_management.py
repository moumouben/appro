from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QMessageBox, QTableWidget, QTableWidgetItem, QFileDialog, QGroupBox,
    QTabWidget, QComboBox, QSpinBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
from pathlib import Path
import subprocess
import os
from src.services.archiving_service import ArchivingService
from src.utils.localization import translator


class ArchiveManagementWidget(QWidget):
    def __init__(self, db, current_user):
        super().__init__()
        self.db = db
        self.current_user = current_user
        self.archiving_service = ArchivingService(db)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("إدارة الأرشيف - Archive Management")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        tabs = QTabWidget()
        
        search_tab = self.create_search_tab()
        stats_tab = self.create_statistics_tab()
        retention_tab = self.create_retention_tab()
        
        tabs.addTab(search_tab, "البحث / Search")
        tabs.addTab(stats_tab, "الإحصائيات / Statistics")
        tabs.addTab(retention_tab, "السياسات / Policies")
        
        layout.addWidget(tabs)
        self.setLayout(layout)

    def create_search_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        search_layout = QHBoxLayout()
        search_label = QLabel("البحث / Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("ابحث عن رقم فاتورة، مورد، أو كلمات مفتاحية...")
        
        search_btn = QPushButton("بحث / Search")
        search_btn.clicked.connect(self.perform_search)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)
        layout.addLayout(search_layout)
        
        self.search_results = QTableWidget()
        self.search_results.setColumnCount(7)
        self.search_results.setHorizontalHeaderLabels([
            "المعرّف / ID",
            "الرقم المرجعي / Reference",
            "النوع / Type",
            "تاريخ المسح / Date",
            "الحجم / Size",
            "المورد / Supplier",
            "الإجراء / Action"
        ])
        layout.addWidget(self.search_results)
        
        action_layout = QHBoxLayout()
        
        view_btn = QPushButton("عرض / View")
        view_btn.clicked.connect(self.view_document)
        action_layout.addWidget(view_btn)
        
        download_btn = QPushButton("تحميل / Download")
        download_btn.clicked.connect(self.download_document)
        action_layout.addWidget(download_btn)
        
        delete_btn = QPushButton("حذف / Delete")
        delete_btn.setStyleSheet("background-color: #ef4444; color: white;")
        delete_btn.clicked.connect(self.delete_document)
        action_layout.addWidget(delete_btn)
        
        layout.addLayout(action_layout)
        
        widget.setLayout(layout)
        return widget

    def create_statistics_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_statistics)
        layout.addWidget(refresh_btn)
        
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(4)
        self.stats_table.setHorizontalHeaderLabels([
            "نوع الوثيقة / Document Type",
            "العدد / Count",
            "الحجم الإجمالي / Total Size",
            "معدل التخزين / Storage (%)"
        ])
        layout.addWidget(self.stats_table)
        
        widget.setLayout(layout)
        return widget

    def create_retention_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        policy_group = QGroupBox("إعداد سياسات الاحتفاظ / Set Retention Policy")
        policy_layout = QVBoxLayout()
        
        form_layout = QHBoxLayout()
        
        doc_type_label = QLabel("نوع الوثيقة / Document Type:")
        self.retention_doc_type = QComboBox()
        self.retention_doc_type.addItems(["invoice", "purchase_order", "contract", "receipt"])
        form_layout.addWidget(doc_type_label)
        form_layout.addWidget(self.retention_doc_type)
        
        days_label = QLabel("أيام الاحتفاظ / Days to Retain:")
        self.retention_days = QSpinBox()
        self.retention_days.setMinimum(1)
        self.retention_days.setMaximum(3650)
        self.retention_days.setValue(365)
        form_layout.addWidget(days_label)
        form_layout.addWidget(self.retention_days)
        
        set_policy_btn = QPushButton("تعيين السياسة / Set Policy")
        set_policy_btn.clicked.connect(self.set_retention_policy)
        form_layout.addWidget(set_policy_btn)
        
        policy_layout.addLayout(form_layout)
        policy_group.setLayout(policy_layout)
        layout.addWidget(policy_group)
        
        auto_delete_btn = QPushButton("تطبيق السياسات والحذف التلقائي / Apply & Auto-Delete")
        auto_delete_btn.setStyleSheet("background-color: #ff9500; color: white;")
        auto_delete_btn.clicked.connect(self.apply_retention_policies)
        layout.addWidget(auto_delete_btn)
        
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget

    def perform_search(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, "تحذير / Warning", "أدخل كلمة البحث / Enter search query")
            return
        
        results = self.archiving_service.search_documents(query)
        self.display_search_results(results)

    def display_search_results(self, results):
        self.search_results.setRowCount(0)
        
        for doc in results:
            row = self.search_results.rowCount()
            self.search_results.insertRow(row)
            
            items = [
                str(doc['id']),
                doc['reference'] or "N/A",
                doc['related_type'] or "N/A",
                doc['scan_date'][:10] if doc['scan_date'] else "N/A",
                f"{(doc['file_size'] or 0) / 1024:.2f} KB",
                doc['keywords'].split(';')[0] if doc['keywords'] else "N/A"
            ]
            
            for col, item_text in enumerate(items):
                self.search_results.setItem(row, col, QTableWidgetItem(item_text))
            
            view_action = QPushButton("👁")
            self.search_results.setCellWidget(row, 6, view_action)
            view_action.clicked.connect(lambda checked, rid=doc['id']: self.view_document(rid))

    def view_document(self, doc_id=None):
        if doc_id is None:
            current_row = self.search_results.currentRow()
            if current_row < 0:
                QMessageBox.warning(self, "تحذير / Warning", "اختر وثيقة أولاً / Select a document first")
                return
            
            doc_id = int(self.search_results.item(current_row, 0).text())
        
        doc = self.archiving_service.get_document_by_id(doc_id)
        if not doc:
            QMessageBox.warning(self, "خطأ / Error", "لم يتم العثور على الوثيقة / Document not found")
            return
        
        file_path = doc['storage_path']
        if os.path.exists(file_path):
            try:
                if os.name == 'nt':
                    os.startfile(file_path)
                else:
                    subprocess.Popen(['xdg-open', file_path])
            except Exception as e:
                QMessageBox.warning(self, "خطأ / Error", f"خطأ فتح الملف: {str(e)}")
        else:
            QMessageBox.warning(self, "خطأ / Error", "الملف غير موجود / File not found")

    def download_document(self):
        current_row = self.search_results.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر وثيقة أولاً / Select a document first")
            return
        
        doc_id = int(self.search_results.item(current_row, 0).text())
        doc = self.archiving_service.get_document_by_id(doc_id)
        
        if not doc:
            return
        
        file_path = doc['storage_path']
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "خطأ / Error", "الملف غير موجود / File not found")
            return
        
        destination, _ = QFileDialog.getSaveFileName(
            self,
            "حفظ الملف / Save File",
            Path(file_path).name,
            "All Files (*)"
        )
        
        if destination:
            try:
                import shutil
                shutil.copy2(file_path, destination)
                QMessageBox.information(self, "نجح / Success", "تم تحميل الملف بنجاح / File downloaded successfully")
            except Exception as e:
                QMessageBox.warning(self, "خطأ / Error", f"خطأ التحميل: {str(e)}")

    def delete_document(self):
        current_row = self.search_results.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "تحذير / Warning", "اختر وثيقة أولاً / Select a document first")
            return
        
        doc_id = int(self.search_results.item(current_row, 0).text())
        
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف / Confirm Delete",
            "هل تريد حذف هذه الوثيقة؟ / Delete this document?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, msg = self.archiving_service.delete_document_secure(doc_id)
            if success:
                QMessageBox.information(self, "نجح / Success", msg)
                self.perform_search()
            else:
                QMessageBox.warning(self, "خطأ / Error", msg)

    def load_statistics(self):
        stats = self.archiving_service.get_document_statistics()
        self.stats_table.setRowCount(0)
        
        total_size = 0
        
        for stat in stats:
            row = self.stats_table.rowCount()
            self.stats_table.insertRow(row)
            
            doc_type = stat['related_type'] or "Unknown"
            count = stat['count'] or 0
            size_mb = (stat['total_size'] or 0) / (1024 * 1024)
            total_size += (stat['total_size'] or 0)
            
            self.stats_table.setItem(row, 0, QTableWidgetItem(doc_type))
            self.stats_table.setItem(row, 1, QTableWidgetItem(str(count)))
            self.stats_table.setItem(row, 2, QTableWidgetItem(f"{size_mb:.2f} MB"))
            self.stats_table.setItem(row, 3, QTableWidgetItem("--"))

    def set_retention_policy(self):
        doc_type = self.retention_doc_type.currentText()
        days = self.retention_days.value()
        
        success, msg = self.archiving_service.setup_retention_policy(doc_type, days)
        
        if success:
            QMessageBox.information(self, "نجح / Success", msg)
        else:
            QMessageBox.warning(self, "خطأ / Error", msg)

    def apply_retention_policies(self):
        reply = QMessageBox.question(
            self,
            "تأكيد التطبيق / Confirm",
            "هل تريد حذف الملفات منتهية الصلاحية؟ / Delete expired files?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, msg = self.archiving_service.apply_retention_policies()
            
            if success:
                QMessageBox.information(self, "نجح / Success", msg)
                self.load_statistics()
            else:
                QMessageBox.warning(self, "خطأ / Error", msg)
