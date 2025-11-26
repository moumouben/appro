from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QDialog, QLabel, QLineEdit, QComboBox, QInputDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from src.database.db import Database
from src.ui.theme import MODERN_COLORS, get_button_style, get_table_style, get_input_style, get_dialog_style

class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = Database()
        self.setWindowTitle("إضافة مستخدم جديد")
        self.setGeometry(400, 200, 480, 440)
        self.setModal(True)
        self.setStyleSheet(get_dialog_style(MODERN_COLORS))
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        
        title = QLabel("👤 إضافة مستخدم جديد")
        title.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {MODERN_COLORS['fg']};")
        layout.addWidget(title)
        
        label_style = QFont('Segoe UI', 11, QFont.Weight.Bold)
        
        layout.addWidget(QLabel("اسم المستخدم:"))
        self.username_input = QLineEdit()
        self.username_input.setMinimumHeight(38)
        self.username_input.setFont(QFont('Segoe UI', 11))
        self.username_input.setStyleSheet(get_input_style(MODERN_COLORS))
        layout.addWidget(self.username_input)
        
        layout.addWidget(QLabel("كلمة السر:"))
        self.password_input = QLineEdit()
        self.password_input.setMinimumHeight(38)
        self.password_input.setFont(QFont('Segoe UI', 11))
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet(get_input_style(MODERN_COLORS))
        layout.addWidget(self.password_input)
        
        layout.addWidget(QLabel("الاسم الكامل:"))
        self.fullname_input = QLineEdit()
        self.fullname_input.setMinimumHeight(38)
        self.fullname_input.setFont(QFont('Segoe UI', 11))
        self.fullname_input.setStyleSheet(get_input_style(MODERN_COLORS))
        layout.addWidget(self.fullname_input)
        
        layout.addWidget(QLabel("البريد الإلكتروني:"))
        self.email_input = QLineEdit()
        self.email_input.setMinimumHeight(38)
        self.email_input.setFont(QFont('Segoe UI', 11))
        self.email_input.setStyleSheet(get_input_style(MODERN_COLORS))
        layout.addWidget(self.email_input)
        
        layout.addWidget(QLabel("الدور:"))
        self.role_combo = QComboBox()
        self.role_combo.setMinimumHeight(38)
        self.role_combo.setFont(QFont('Segoe UI', 11))
        self.role_combo.addItems(['user', 'admin', 'manager'])
        self.role_combo.setStyleSheet(get_input_style(MODERN_COLORS))
        layout.addWidget(self.role_combo)
        
        layout.addStretch()
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        save_btn = QPushButton("حفظ")
        save_btn.setMinimumHeight(42)
        save_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        save_btn.clicked.connect(self.save_user)
        save_btn.setStyleSheet(get_button_style('success', MODERN_COLORS, 'large'))
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setMinimumHeight(42)
        cancel_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet(get_button_style('danger', MODERN_COLORS, 'large'))
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def save_user(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        fullname = self.fullname_input.text().strip()
        email = self.email_input.text().strip()
        role = self.role_combo.currentText()
        
        if not all([username, password, fullname]):
            QMessageBox.warning(self, "خطأ", "يرجى ملء الحقول المطلوبة!")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "خطأ", "كلمة السر يجب أن تكون 6 أحرف على الأقل!")
            return
        
        success, message = self.db.add_user(username, password, fullname, role, email)
        
        if success:
            QMessageBox.information(self, "نجاح", message)
            self.accept()
        else:
            QMessageBox.critical(self, "خطأ", message)

class UserManagementWidget(QWidget):
    def __init__(self, db=None):
        super().__init__()
        self.db = db or Database()
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)
        
        title = QLabel("👥 إدارة المستخدمين")
        title.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {MODERN_COLORS['fg']};")
        layout.addWidget(title)
        
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels(['اسم المستخدم', 'الاسم الكامل', 'البريد الإلكتروني', 'الدور', 'تاريخ الإنشاء', 'الحالة'])
        self.users_table.setStyleSheet(get_table_style(MODERN_COLORS))
        self.users_table.verticalHeader().setDefaultSectionSize(45)
        layout.addWidget(self.users_table)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        add_btn = QPushButton("➕ إضافة مستخدم")
        add_btn.setMinimumHeight(42)
        add_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        add_btn.clicked.connect(self.add_user)
        add_btn.setStyleSheet(get_button_style('success', MODERN_COLORS))
        button_layout.addWidget(add_btn)
        
        edit_btn = QPushButton("✏️ تعديل")
        edit_btn.setMinimumHeight(42)
        edit_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        edit_btn.clicked.connect(self.edit_user)
        edit_btn.setStyleSheet(get_button_style('info', MODERN_COLORS))
        button_layout.addWidget(edit_btn)
        
        reset_pwd_btn = QPushButton("🔑 إعادة تعيين كلمة السر")
        reset_pwd_btn.setMinimumHeight(42)
        reset_pwd_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        reset_pwd_btn.clicked.connect(self.reset_password)
        reset_pwd_btn.setStyleSheet(get_button_style('warning', MODERN_COLORS))
        button_layout.addWidget(reset_pwd_btn)
        
        delete_btn = QPushButton("🗑️ حذف")
        delete_btn.setMinimumHeight(42)
        delete_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        delete_btn.clicked.connect(self.delete_user)
        delete_btn.setStyleSheet(get_button_style('danger', MODERN_COLORS))
        button_layout.addWidget(delete_btn)
        
        refresh_btn = QPushButton("🔄 تحديث")
        refresh_btn.setMinimumHeight(42)
        refresh_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        refresh_btn.clicked.connect(self.load_users)
        refresh_btn.setStyleSheet(get_button_style('primary', MODERN_COLORS))
        button_layout.addWidget(refresh_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_users(self):
        self.users_table.setRowCount(0)
        users = self.db.get_all_users()
        
        for row, user in enumerate(users):
            self.users_table.insertRow(row)
            
            self.users_table.setItem(row, 0, QTableWidgetItem(user['username']))
            self.users_table.setItem(row, 1, QTableWidgetItem(user['full_name'] or ''))
            self.users_table.setItem(row, 2, QTableWidgetItem(user['email'] or ''))
            self.users_table.setItem(row, 3, QTableWidgetItem(user['role']))
            
            date_str = user['date_created'][:10] if user['date_created'] else ''
            self.users_table.setItem(row, 4, QTableWidgetItem(date_str))
            
            status = 'نشط' if user['actif'] else 'معطل'
            status_item = QTableWidgetItem(status)
            if not user['actif']:
                status_item.setForeground(QColor('#ef4444'))
            else:
                status_item.setForeground(QColor('#10b981'))
            self.users_table.setItem(row, 5, status_item)
        
        self.users_table.resizeColumnsToContents()
    
    def add_user(self):
        dialog = AddUserDialog(self)
        if dialog.exec():
            self.load_users()
    
    def edit_user(self):
        current_row = self.users_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "خطأ", "يرجى اختيار مستخدم!")
            return
        
        QMessageBox.information(self, "ملاحظة", "يمكن تعديل المستخدم من خلال إعادة تعيين كلمة السر أو حذف وإضافة مستخدم جديد")
    
    def reset_password(self):
        current_row = self.users_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "خطأ", "يرجى اختيار مستخدم!")
            return
        
        username = self.users_table.item(current_row, 0).text()
        new_password, ok = QInputDialog.getText(
            self, 
            "إعادة تعيين كلمة السر",
            f"أدخل كلمة السر الجديدة للمستخدم {username}:",
            QLineEdit.EchoMode.Password
        )
        
        if ok and new_password:
            if len(new_password) < 6:
                QMessageBox.warning(self, "خطأ", "كلمة السر يجب أن تكون 6 أحرف على الأقل!")
                return
            
            user_row = self.users_table.item(current_row, 0)
            if user_row:
                user_id = None
                for user in self.db.get_all_users():
                    if user['username'] == username:
                        user_id = user['id']
                        break
                
                if user_id:
                    success, message = self.db.reset_user_password(user_id, new_password)
                    if success:
                        QMessageBox.information(self, "نجاح", message)
                    else:
                        QMessageBox.critical(self, "خطأ", message)
    
    def delete_user(self):
        current_row = self.users_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "خطأ", "يرجى اختيار مستخدم!")
            return
        
        username = self.users_table.item(current_row, 0).text()
        
        reply = QMessageBox.warning(
            self,
            "تأكيد الحذف",
            f"هل أنت متأكد من حذف المستخدم {username}؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            user_id = None
            for user in self.db.get_all_users():
                if user['username'] == username:
                    user_id = user['id']
                    break
            
            if user_id:
                success, message = self.db.delete_user(user_id)
                if success:
                    QMessageBox.information(self, "نجاح", message)
                    self.load_users()
                else:
                    QMessageBox.critical(self, "خطأ", message)
