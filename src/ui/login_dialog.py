from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFrame, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon, QPixmap
from src.database.db import Database
from src.ui.theme import MODERN_COLORS, get_button_style, get_input_style, get_dialog_style, get_label_style

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_user = None
        self.setWindowTitle("ETUSAT APPROVISIONNEMENT - Connexion")
        self.setFixedSize(500, 650)
        self.setModal(True)
        
        # Style moderne pour le dialog
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {MODERN_COLORS['bg']};
            }}
        """)
        
        self.init_ui()
    
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ==== HEADER AVEC LOGO ====
        header_frame = QFrame()
        header_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {MODERN_COLORS['primary']}, 
                    stop:1 {MODERN_COLORS['secondary']});
                border: none;
            }}
        """)
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(40, 30, 40, 30)
        header_layout.setSpacing(10)
        
        # Logo
        try:
            import os
            import sys
            # Get the directory where the executable is located
            if getattr(sys, 'frozen', False):
                # Running as compiled executable
                base_path = sys._MEIPASS
            else:
                # Running as script
                base_path = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            
            logo_path = os.path.join(base_path, "LOGO ETUSAT 2022 01.png")
            if os.path.exists(logo_path):
                logo_pixmap = QPixmap(logo_path)
                if not logo_pixmap.isNull():
                    logo_label = QLabel()
                    logo_label.setAlignment(Qt.AlignCenter)
                    scaled_pixmap = logo_pixmap.scaled(
                        100, 100,
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                    logo_label.setPixmap(scaled_pixmap)
                    header_layout.addWidget(logo_label)
        except Exception:
            pass  # Continue without logo if not found
        
        # Titre
        title = QLabel("ETUSAT APPROVISIONNEMENT")
        title.setFont(QFont('Segoe UI', 24, QFont.Weight.Bold))
        title.setStyleSheet("color: white; letter-spacing: 1px;")
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)
        
        # Sous-titre
        subtitle = QLabel("Système de Gestion des Approvisionnements")
        subtitle.setFont(QFont('Segoe UI', 14))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.95);")
        subtitle.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle)
        
        version_label = QLabel("Version 2.0")
        version_label.setFont(QFont('Segoe UI', 11))
        version_label.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        version_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(version_label)
        
        main_layout.addWidget(header_frame)
        
        # ==== FORMULAIRE ====
        form_container = QWidget()
        form_container.setStyleSheet(f"background-color: {MODERN_COLORS['bg']};")
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(50, 40, 50, 30)
        form_layout.setSpacing(20)
        
        # Label de connexion
        login_title = QLabel("🔐 Connexion")
        login_title.setStyleSheet(get_label_style(MODERN_COLORS, 'title'))
        login_title.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(login_title)
        
        # Username
        username_container = QVBoxLayout()
        username_container.setSpacing(8)
        
        username_label = QLabel("Nom d'utilisateur")
        username_label.setStyleSheet(get_label_style(MODERN_COLORS, 'normal'))
        username_container.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Entrez votre nom d'utilisateur...")
        self.username_input.setMinimumHeight(45)
        self.username_input.setStyleSheet(get_input_style(MODERN_COLORS))
        self.username_input.returnPressed.connect(self.login)
        username_container.addWidget(self.username_input)
        form_layout.addLayout(username_container)
        
        # Password
        password_container = QVBoxLayout()
        password_container.setSpacing(8)
        
        password_label = QLabel("Mot de passe")
        password_label.setStyleSheet(get_label_style(MODERN_COLORS, 'normal'))
        password_container.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Entrez votre mot de passe...")
        self.password_input.setMinimumHeight(45)
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet(get_input_style(MODERN_COLORS))
        self.password_input.returnPressed.connect(self.login)
        password_container.addWidget(self.password_input)
        form_layout.addLayout(password_container)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        self.login_btn = QPushButton("Se connecter")
        self.login_btn.setMinimumHeight(48)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.login)
        self.login_btn.setStyleSheet(get_button_style('primary', MODERN_COLORS, 'large'))
        button_layout.addWidget(self.login_btn, 2)
        
        self.exit_btn = QPushButton("Quitter")
        self.exit_btn.setMinimumHeight(48)
        self.exit_btn.setCursor(Qt.PointingHandCursor)
        self.exit_btn.clicked.connect(self.reject)
        self.exit_btn.setStyleSheet(get_button_style('danger', MODERN_COLORS, 'large'))
        button_layout.addWidget(self.exit_btn, 1)
        
        form_layout.addLayout(button_layout)
        
        main_layout.addWidget(form_container)
        
        # ==== FOOTER ====
        footer_frame = QFrame()
        footer_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {MODERN_COLORS['bg_light']};
                border-top: 1px solid {MODERN_COLORS['border_light']};
            }}
        """)
        footer_layout = QVBoxLayout(footer_frame)
        footer_layout.setContentsMargins(20, 15, 20, 15)
        footer_layout.setSpacing(6)
        
        copyright_label = QLabel("© 2025 ETUSAT - Tous droits réservés")
        copyright_label.setFont(QFont('Segoe UI', 9, QFont.Weight.Bold))
        copyright_label.setStyleSheet(f"color: {MODERN_COLORS['primary']};")
        copyright_label.setAlignment(Qt.AlignCenter)
        footer_layout.addWidget(copyright_label)
        
        contact_label = QLabel("📞 043-61-05-58  •  📧 etusatcontact@gmail.com")
        contact_label.setFont(QFont('Segoe UI', 8))
        contact_label.setStyleSheet(f"color: {MODERN_COLORS['fg_light']};")
        contact_label.setAlignment(Qt.AlignCenter)
        footer_layout.addWidget(contact_label)
        
        developer_label = QLabel("Développé par: M. Benabderrahmane Mouateze")
        developer_label.setFont(QFont('Segoe UI', 8))
        developer_label.setStyleSheet(f"color: {MODERN_COLORS['fg_lighter']};")
        developer_label.setAlignment(Qt.AlignCenter)
        footer_layout.addWidget(developer_label)
        
        main_layout.addWidget(footer_frame)
        
        self.setLayout(main_layout)
        self.username_input.setFocus()
    
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(
                self, 
                "Erreur", 
                "Veuillez entrer le nom d'utilisateur et le mot de passe!",
                QMessageBox.StandardButton.Ok
            )
            return
        
        user = self.db.authenticate_user(username, password)
        
        if user:
            self.current_user = user
            self.accept()
        else:
            QMessageBox.critical(
                self, 
                "Échec de connexion", 
                "Nom d'utilisateur ou mot de passe invalide!",
                QMessageBox.StandardButton.Ok
            )
            self.password_input.clear()
            self.username_input.setFocus()
    
    def get_current_user(self):
        return self.current_user
