from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFrame, QGraphicsDropShadowEffect, QCheckBox
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, QTimer
from PyQt6.QtGui import QFont, QIcon, QPixmap, QColor
from src.database.db import Database
from src.ui.theme_ultra_modern import ULTRA_MODERN_COLORS, get_ultra_modern_stylesheet

class UltraModernLoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_user = None
        self.setWindowTitle("🚀 etusat approvisionnement - Ultra Modern Login")
        self.setFixedSize(520, 700)
        self.setModal(True)
        
        self.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ULTRA_MODERN_COLORS['gradient_start']}, 
                    stop:0.5 {ULTRA_MODERN_COLORS['gradient_end']},
                    stop:1 {ULTRA_MODERN_COLORS['sidebar']});
            }}
        """)
        
        self.init_ui()
        self.animate_entrance()
    
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        top_spacer = QFrame()
        top_spacer.setFixedHeight(40)
        top_spacer.setStyleSheet("background: transparent;")
        main_layout.addWidget(top_spacer)
        
        login_card = QFrame()
        login_card.setObjectName("loginCard")
        login_card.setStyleSheet(f"""
            QFrame#loginCard {{
                background-color: white;
                border-radius: 25px;
                padding: 0px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setXOffset(0)
        shadow.setYOffset(10)
        shadow.setColor(QColor(0, 0, 0, 80))
        login_card.setGraphicsEffect(shadow)
        
        card_layout = QVBoxLayout(login_card)
        card_layout.setContentsMargins(50, 40, 50, 40)
        card_layout.setSpacing(25)
        
        logo_container = QFrame()
        logo_container.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ULTRA_MODERN_COLORS['primary']}, 
                    stop:1 {ULTRA_MODERN_COLORS['primary_light']});
                border-radius: 20px;
                padding: 25px;
            }}
        """)
        
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setSpacing(12)
        
        logo_pixmap = QPixmap(r"C:\Users\INFORMATICIEN_ETUS\Desktop\appro\LOGO ETUSAT 2022 01.png")
        if not logo_pixmap.isNull():
            logo_label = QLabel()
            logo_label.setAlignment(Qt.AlignCenter)
            logo_label.setPixmap(
                logo_pixmap.scaled(
                    100, 100,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )
            logo_layout.addWidget(logo_label)
        
        icon_label = QLabel("🚀")
        icon_label.setFont(QFont('Segoe UI Emoji', 48))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent;")
        logo_layout.addWidget(icon_label)
        
        title = QLabel("ETUSAT")
        title.setFont(QFont('Segoe UI', 32, QFont.Weight.ExtraBold))
        title.setStyleSheet("""
            color: white;
            background: transparent;
            letter-spacing: 3px;
        """)
        title.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(title)
        
        subtitle = QLabel("Approvisionnement v2.1.1")
        subtitle.setFont(QFont('Segoe UI', 12, QFont.Weight.Medium))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.95); background: transparent;")
        subtitle.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(subtitle)
        
        card_layout.addWidget(logo_container)
        
        welcome_label = QLabel("Bienvenue! 👋")
        welcome_label.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        welcome_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text']}; margin-top: 10px;")
        welcome_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(welcome_label)
        
        info_label = QLabel("Connectez-vous pour continuer")
        info_label.setFont(QFont('Segoe UI', 11))
        info_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text_light']};")
        info_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(info_label)
        
        form_container = QFrame()
        form_container.setStyleSheet("background: transparent;")
        form_layout = QVBoxLayout(form_container)
        form_layout.setSpacing(18)
        
        username_label = QLabel("👤 Nom d'utilisateur")
        username_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        username_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text']};")
        form_layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Entrez votre nom d'utilisateur")
        self.username_input.setMinimumHeight(50)
        self.username_input.setFont(QFont('Segoe UI', 13))
        self.username_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {ULTRA_MODERN_COLORS['bg']};
                border: 2px solid {ULTRA_MODERN_COLORS['border']};
                border-radius: 12px;
                padding: 12px 18px;
                font-size: 13px;
                color: {ULTRA_MODERN_COLORS['text']};
            }}
            QLineEdit:focus {{
                border: 2px solid {ULTRA_MODERN_COLORS['primary']};
                background-color: white;
            }}
            QLineEdit:hover {{
                border-color: {ULTRA_MODERN_COLORS['primary_light']};
            }}
        """)
        self.username_input.returnPressed.connect(self.login)
        form_layout.addWidget(self.username_input)
        
        password_label = QLabel("🔐 Mot de passe")
        password_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        password_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text']};")
        form_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Entrez votre mot de passe")
        self.password_input.setMinimumHeight(50)
        self.password_input.setFont(QFont('Segoe UI', 13))
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {ULTRA_MODERN_COLORS['bg']};
                border: 2px solid {ULTRA_MODERN_COLORS['border']};
                border-radius: 12px;
                padding: 12px 18px;
                font-size: 13px;
                color: {ULTRA_MODERN_COLORS['text']};
            }}
            QLineEdit:focus {{
                border: 2px solid {ULTRA_MODERN_COLORS['primary']};
                background-color: white;
            }}
            QLineEdit:hover {{
                border-color: {ULTRA_MODERN_COLORS['primary_light']};
            }}
        """)
        self.password_input.returnPressed.connect(self.login)
        form_layout.addWidget(self.password_input)
        
        remember_checkbox = QCheckBox("Se souvenir de moi")
        remember_checkbox.setFont(QFont('Segoe UI', 10))
        remember_checkbox.setStyleSheet(f"""
            QCheckBox {{
                color: {ULTRA_MODERN_COLORS['text_light']};
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 5px;
                border: 2px solid {ULTRA_MODERN_COLORS['border']};
            }}
            QCheckBox::indicator:checked {{
                background-color: {ULTRA_MODERN_COLORS['primary']};
                border-color: {ULTRA_MODERN_COLORS['primary']};
            }}
        """)
        form_layout.addWidget(remember_checkbox)
        
        card_layout.addWidget(form_container)
        
        self.login_button = QPushButton("🚀 Se Connecter")
        self.login_button.setMinimumHeight(55)
        self.login_button.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ULTRA_MODERN_COLORS['primary']}, 
                    stop:1 {ULTRA_MODERN_COLORS['primary_light']});
                color: white;
                border: none;
                border-radius: 12px;
                font-weight: 700;
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 2px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ULTRA_MODERN_COLORS['primary_light']}, 
                    stop:1 {ULTRA_MODERN_COLORS['primary']});
            }}
            QPushButton:pressed {{
                background: {ULTRA_MODERN_COLORS['primary_dark']};
            }}
        """)
        self.login_button.clicked.connect(self.login)
        
        login_shadow = QGraphicsDropShadowEffect()
        login_shadow.setBlurRadius(20)
        login_shadow.setXOffset(0)
        login_shadow.setYOffset(5)
        login_shadow.setColor(QColor(108, 99, 255, 100))
        self.login_button.setGraphicsEffect(login_shadow)
        
        card_layout.addWidget(self.login_button)
        
        footer_label = QLabel("🔒 Connexion sécurisée SSL")
        footer_label.setFont(QFont('Segoe UI', 9))
        footer_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text_light']};")
        footer_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(footer_label)
        
        copyright_label = QLabel("© 2025 ETUSAT - 📞 043-61-05-58 - 📧 etusatcontact@gmail.com")
        copyright_label.setFont(QFont('Segoe UI', 8))
        copyright_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text_light']};")
        copyright_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(copyright_label)
        
        developer_label = QLabel("👨‍💻 Développé par: M. Benabderrahmane Mouateze")
        developer_label.setFont(QFont('Segoe UI', 8, QFont.Weight.Medium))
        developer_label.setStyleSheet(f"color: {ULTRA_MODERN_COLORS['text_light']};")
        developer_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(developer_label)
        
        main_layout.addWidget(login_card, alignment=Qt.AlignCenter)
        
        bottom_spacer = QFrame()
        bottom_spacer.setFixedHeight(40)
        bottom_spacer.setStyleSheet("background: transparent;")
        main_layout.addWidget(bottom_spacer)
        
        self.setLayout(main_layout)
        
        self.username_input.setFocus()
    
    def animate_entrance(self):
        self.setWindowOpacity(0)
        
        opacity_animation = QPropertyAnimation(self, b"windowOpacity")
        opacity_animation.setDuration(600)
        opacity_animation.setStartValue(0)
        opacity_animation.setEndValue(1)
        opacity_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        opacity_animation.start()
    
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            self.shake_animation()
            QMessageBox.warning(
                self,
                "⚠️ Champs requis",
                "Veuillez entrer votre nom d'utilisateur et mot de passe."
            )
            return
        
        user = self.db.authenticate_user(username, password)
        if user:
            self.current_user = user
            
            self.login_button.setText("✅ Connexion réussie!")
            self.login_button.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {ULTRA_MODERN_COLORS['success']}, 
                        stop:1 #00C853);
                    color: white;
                    border: none;
                    border-radius: 12px;
                }}
            """)
            
            QTimer.singleShot(500, self.accept)
        else:
            self.shake_animation()
            self.password_input.clear()
            QMessageBox.critical(
                self,
                "❌ Erreur de connexion",
                "Nom d'utilisateur ou mot de passe incorrect."
            )
    
    def shake_animation(self):
        original_pos = self.pos()
        
        animation = QPropertyAnimation(self, b"geometry")
        animation.setDuration(500)
        animation.setLoopCount(1)
        
        for i in range(4):
            offset = 10 if i % 2 == 0 else -10
            animation.setKeyValueAt(i / 4, QRect(
                original_pos.x() + offset,
                original_pos.y(),
                self.width(),
                self.height()
            ))
        
        animation.setEndValue(QRect(
            original_pos.x(),
            original_pos.y(),
            self.width(),
            self.height()
        ))
        animation.start()
    
    def get_current_user(self):
        return self.current_user
