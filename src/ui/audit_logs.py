from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QMessageBox, QComboBox, QDateEdit,
    QTabWidget, QGroupBox, QFormLayout, QSpinBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from src.services.audit_service import AuditService
from src.utils.localization import translator
from src.ui.theme import get_table_style


class AuditLogsWidget(QWidget):
    def __init__(self, db, current_user):
        super().__init__()
        self.db = db
        self.current_user = current_user
        self.audit_service = AuditService(db)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("سجلات التدقيق - Audit Logs")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        tabs = QTabWidget()
        
        logs_tab = self.create_logs_tab()
        activity_tab = self.create_activity_tab()
        risk_tab = self.create_risk_tab()
        stats_tab = self.create_stats_tab()
        
        tabs.addTab(logs_tab, "السجلات / Logs")
        tabs.addTab(activity_tab, "نشاط المستخدم / User Activity")
        tabs.addTab(risk_tab, "العمليات الخطيرة / High Risk")
        tabs.addTab(stats_tab, "الإحصائيات / Statistics")
        
        layout.addWidget(tabs)
        self.setLayout(layout)

    def create_logs_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        filters_group = QGroupBox("المرشحات / Filters")
        filters_layout = QFormLayout()
        
        self.user_combo = QComboBox()
        self.user_combo.addItem("الكل / All", None)
        self.load_users()
        filters_layout.addRow("المستخدم / User:", self.user_combo)
        
        self.module_combo = QComboBox()
        self.module_combo.addItems(["الكل / All", "Suppliers", "Articles", "Purchase Orders", "Invoices", "Equipment"])
        filters_layout.addRow("الوحدة / Module:", self.module_combo)
        
        self.action_combo = QComboBox()
        self.action_combo.addItems(["الكل / All", "CREATE", "UPDATE", "DELETE", "APPROVAL"])
        filters_layout.addRow("الإجراء / Action:", self.action_combo)
        
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-7))
        filters_layout.addRow("من التاريخ / From:", self.date_from)
        
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        filters_layout.addRow("إلى التاريخ / To:", self.date_to)
        
        filters_group.setLayout(filters_layout)
        layout.addWidget(filters_group)
        
        button_layout = QHBoxLayout()
        
        search_btn = QPushButton("البحث / Search")
        search_btn.clicked.connect(self.search_logs)
        button_layout.addWidget(search_btn)
        
        export_btn = QPushButton("تصدير / Export")
        export_btn.clicked.connect(self.export_logs)
        button_layout.addWidget(export_btn)
        
        cleanup_btn = QPushButton("تنظيف السجلات القديمة / Cleanup")
        cleanup_btn.setStyleSheet("background-color: #ff9500; color: white;")
        cleanup_btn.clicked.connect(self.cleanup_logs)
        button_layout.addWidget(cleanup_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(10)
        self.logs_table.setHorizontalHeaderLabels([
            "التاريخ / Date", "المستخدم / User", "الإجراء / Action",
            "الوحدة / Module", "نوع الكيان / Type", "الكيان / Entity",
            "العملية / Operation", "الحالة / Status", "المشاهدات / Views", "الإجراء / Action"
        ])
        self.logs_table.verticalHeader().setDefaultSectionSize(50)
        self.logs_table.setStyleSheet(get_table_style())
        layout.addWidget(self.logs_table)
        
        widget.setLayout(layout)
        return widget

    def create_activity_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        filter_layout = QHBoxLayout()
        
        activity_user_label = QLabel("المستخدم / User:")
        self.activity_user_combo = QComboBox()
        self.load_users_activity()
        filter_layout.addWidget(activity_user_label)
        filter_layout.addWidget(self.activity_user_combo)
        
        days_label = QLabel("الأيام / Days:")
        self.days_spin = QSpinBox()
        self.days_spin.setMinimum(1)
        self.days_spin.setMaximum(365)
        self.days_spin.setValue(30)
        filter_layout.addWidget(days_label)
        filter_layout.addWidget(self.days_spin)
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_user_activity)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(7)
        self.activity_table.setHorizontalHeaderLabels([
            "التاريخ / Date", "الإجراء / Action", "الوحدة / Module",
            "الكيان / Entity", "الحالة / Status", "الملاحظات / Notes", "التفاصيل / Details"
        ])
        self.activity_table.verticalHeader().setDefaultSectionSize(50)
        self.activity_table.setStyleSheet(get_table_style())
        layout.addWidget(self.activity_table)
        
        widget.setLayout(layout)
        return widget

    def create_risk_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("العمليات عالية الخطورة من آخر 7 أيام / High-Risk Operations (Last 7 Days)")
        info_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        info_label.setStyleSheet("color: #ef4444;")
        layout.addWidget(info_label)
        
        self.risk_table = QTableWidget()
        self.risk_table.setColumnCount(8)
        self.risk_table.setHorizontalHeaderLabels([
            "التاريخ / Date", "المستخدم / User", "الإجراء / Action",
            "الكيان / Entity", "الموديول / Module", "القيم القديمة / Old Values",
            "القيم الجديدة / New Values", "الملاحظات / Notes"
        ])
        self.risk_table.verticalHeader().setDefaultSectionSize(50)
        self.risk_table.setStyleSheet(get_table_style())
        layout.addWidget(self.risk_table)
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_high_risk)
        layout.addWidget(refresh_btn)
        
        widget.setLayout(layout)
        self.load_high_risk()
        
        return widget

    def create_stats_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("إحصائيات العمليات / Operation Statistics")
        info_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        layout.addWidget(info_label)
        
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(5)
        self.stats_table.setHorizontalHeaderLabels([
            "الوحدة / Module", "الإجراء / Action", "العدد / Count",
            "الحالة / Status", "النسبة (%)"
        ])
        self.stats_table.verticalHeader().setDefaultSectionSize(50)
        self.stats_table.setStyleSheet(get_table_style())
        layout.addWidget(self.stats_table)
        
        refresh_btn = QPushButton("تحديث / Refresh")
        refresh_btn.clicked.connect(self.load_statistics)
        layout.addWidget(refresh_btn)
        
        widget.setLayout(layout)
        self.load_statistics()
        
        return widget

    def load_users(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT id, full_name FROM users')
            users = cursor.fetchall()
            conn.close()
            
            for user in users:
                self.user_combo.addItem(user['full_name'], user['id'])
        except Exception:
            pass

    def load_users_activity(self):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT id, full_name FROM users')
            users = cursor.fetchall()
            conn.close()
            
            for user in users:
                self.activity_user_combo.addItem(user['full_name'], user['id'])
        except Exception:
            pass

    def search_logs(self):
        filters = {}
        
        user_id = self.user_combo.currentData()
        if user_id:
            filters['user_id'] = user_id
        
        module = self.module_combo.currentText()
        if module != "الكل / All":
            filters['module'] = module
        
        action = self.action_combo.currentText()
        if action != "الكل / All":
            filters['action'] = action
        
        filters['date_start'] = self.date_from.date().toString('yyyy-MM-dd')
        filters['date_end'] = self.date_to.date().toString('yyyy-MM-dd')
        
        logs = self.audit_service.get_audit_logs(filters)
        self.display_logs(logs)

    def display_logs(self, logs):
        self.logs_table.setRowCount(0)
        
        for log in logs:
            row = self.logs_table.rowCount()
            self.logs_table.insertRow(row)
            
            items = [
                log['timestamp'][:19],
                log['username'],
                log['action'],
                log['module'] or '',
                log['entity_type'] or '',
                log['entity_name'] or '',
                log['operation'] or '',
                log['status'],
                ''
            ]
            
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                
                if log['action'] == 'DELETE':
                    item.setBackground(QColor(255, 200, 200))
                elif log['action'] == 'CREATE':
                    item.setBackground(QColor(200, 255, 200))
                elif log['action'] == 'UPDATE':
                    item.setBackground(QColor(200, 200, 255))
                
                self.logs_table.setItem(row, col, item)

    def load_user_activity(self):
        user_id = self.activity_user_combo.currentData()
        days = self.days_spin.value()
        
        if user_id:
            activity = self.audit_service.get_user_activity(user_id, days)
            self.activity_table.setRowCount(0)
            
            for log in activity:
                row = self.activity_table.rowCount()
                self.activity_table.insertRow(row)
                
                items = [
                    log['timestamp'][:19],
                    log['action'],
                    log['module'] or '',
                    log['entity_name'] or '',
                    log['status'],
                    log['notes'] or '',
                    'عرض'
                ]
                
                for col, text in enumerate(items):
                    self.activity_table.setItem(row, col, QTableWidgetItem(text))

    def load_high_risk(self):
        high_risk = self.audit_service.get_high_risk_activities()
        self.risk_table.setRowCount(0)
        
        for log in high_risk:
            row = self.risk_table.rowCount()
            self.risk_table.insertRow(row)
            
            items = [
                log['timestamp'][:19],
                log['username'],
                log['action'],
                log['entity_name'] or '',
                log['module'] or '',
                log['old_values'][:30] if log['old_values'] else '',
                log['new_values'][:30] if log['new_values'] else '',
                log['notes'] or ''
            ]
            
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                item.setBackground(QColor(255, 200, 150))
                self.risk_table.setItem(row, col, item)

    def load_statistics(self):
        stats = self.audit_service.get_module_statistics()
        self.stats_table.setRowCount(0)
        
        total = sum(s['count'] for s in stats)
        
        for stat in stats:
            row = self.stats_table.rowCount()
            self.stats_table.insertRow(row)
            
            percentage = (stat['count'] / total * 100) if total > 0 else 0
            
            items = [
                stat['module'] or 'Unknown',
                stat['action'],
                str(stat['count']),
                stat['status'] or '',
                f"{percentage:.1f}%"
            ]
            
            for col, text in enumerate(items):
                self.stats_table.setItem(row, col, QTableWidgetItem(text))

    def export_logs(self):
        try:
            filters = {}
            if self.user_combo.currentData():
                filters['user_id'] = self.user_combo.currentData()
            
            data = self.audit_service.export_audit_logs(filters)
            
            QMessageBox.information(self, "نجح / Success", 
                                  f"تم تصدير {len(data)} سجل بنجاح")
        except Exception as e:
            QMessageBox.warning(self, "خطأ / Error", str(e))

    def cleanup_logs(self):
        reply = QMessageBox.question(
            self, "تأكيد / Confirm",
            "هل تريد حذف السجلات الأقدم من سنة واحدة؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, msg = self.audit_service.cleanup_old_logs(365)
            
            if success:
                QMessageBox.information(self, "نجح / Success", msg)
            else:
                QMessageBox.warning(self, "خطأ / Error", msg)

    def refresh_ui(self):
        pass
