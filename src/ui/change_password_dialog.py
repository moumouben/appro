from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from src.database.db import Database

class ChangePasswordDialog(QDialog):
    def __init__(self, username, parent=None):
        super().__init__(parent)
        self.username = username
        self.db = Database()
        self.setWindowTitle("تغيير كلمة السر - Change Password")
        self.setGeometry(400, 200, 450, 350)
        self.setModal(True)
        self.setStyleSheet("""
            QDialog {
                background-color: #f9fafb;
            }
        """)
        
        self.init_ui()
    
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(15)
        
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                          stop:0 #6366f1, 
                                          stop:1 #10b981);
                border-radius: 10px;
                padding: 15px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        
        title = QLabel("🔐 تغيير كلمة السر")
        title.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)
        
        subtitle = QLabel(f"المستخدم: {self.username}")
        subtitle.setFont(QFont('Segoe UI', 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        subtitle.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle)
        
        main_layout.addWidget(header_frame)
        
        form_layout = QVBoxLayout()
        form_layout.setSpacing(12)
        
        old_password_label = QLabel("👤 كلمة السر القديمة:")
        old_password_label.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        old_password_label.setStyleSheet("color: #1f2937;")
        form_layout.addWidget(old_password_label)
        
        self.old_password_input = QLineEdit()
        self.old_password_input.setPlaceholderText("أدخل كلمة السر القديمة")
        self.old_password_input.setMinimumHeight(40)
        self.old_password_input.setFont(QFont('Segoe UI', 11))
        self.old_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.old_password_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e5e7eb;
                border-radius: 6px;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border: 2px solid #6366f1;
                background-color: #f9fafb;
            }
        """)
        form_layout.addWidget(self.old_password_input)
        
        new_password_label = QLabel("🔑 كلمة السر الجديدة:")
        new_password_label.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        new_password_label.setStyleSheet("color: #1f2937;")
        form_layout.addWidget(new_password_label)
        
        self.new_password_input = QLineEdit()
        self.new_password_input.setPlaceholderText("أدخل كلمة السر الجديدة")
        self.new_password_input.setMinimumHeight(40)
        self.new_password_input.setFont(QFont('Segoe UI', 11))
        self.new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e5e7eb;
                border-radius: 6px;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border: 2px solid #6366f1;
                background-color: #f9fafb;
            }
        """)
        form_layout.addWidget(self.new_password_input)
        
        confirm_password_label = QLabel("✓ تأكيد كلمة السر:")
        confirm_password_label.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        confirm_password_label.setStyleSheet("color: #1f2937;")
        form_layout.addWidget(confirm_password_label)
        
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("أعد إدخال كلمة السر الجديدة")
        self.confirm_password_input.setMinimumHeight(40)
        self.confirm_password_input.setFont(QFont('Segoe UI', 11))
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e5e7eb;
                border-radius: 6px;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border: 2px solid #6366f1;
                background-color: #f9fafb;
            }
        """)
        self.confirm_password_input.returnPressed.connect(self.change_password)
        form_layout.addWidget(self.confirm_password_input)
        
        main_layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        save_btn = QPushButton("✓ حفظ التغييرات")
        save_btn.setMinimumHeight(40)
        save_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self.change_password)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #047857;
            }
        """)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("✕ إلغاء")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dc2626;
            }
            QPushButton:pressed {
                background-color: #b91c1c;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        self.old_password_input.setFocus()
    
    def change_password(self):
        old_password = self.old_password_input.text().strip()
        new_password = self.new_password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        
        if not all([old_password, new_password, confirm_password]):
            QMessageBox.warning(self, "خطأ", "يرجى ملء جميع الحقول!")
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, "خطأ", "كلمات السر الجديدة غير متطابقة!")
            self.new_password_input.clear()
            self.confirm_password_input.clear()
            self.new_password_input.setFocus()
            return
        
        if len(new_password) < 6:
            QMessageBox.warning(self, "خطأ", "كلمة السر يجب أن تكون 6 أحرف على الأقل!")
            return
        
        success, message = self.db.change_password(self.username, old_password, new_password)
        
        if success:
            QMessageBox.information(self, "نجاح", message)
            self.accept()
        else:
            QMessageBox.critical(self, "خطأ", message)
            self.old_password_input.clear()
            self.old_password_input.setFocus()
