from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QStackedWidget, QLabel, QFrame, QGraphicsDropShadowEffect,
    QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QColor, QIcon
from src.utils.localization import translator
from src.utils.export_import import ExportImportManager
from src.utils.notifications import NotificationManager
from src.database.db import Database
from src.ui.theme_ultra_modern import ULTRA_MODERN_COLORS, get_ultra_modern_stylesheet
from src.ui.suppliers import SuppliersWidget
from src.ui.articles import ArticlesWidget
from src.ui.purchase_requests import PurchaseRequestsWidget
from src.ui.purchase_orders import PurchaseOrdersWidget
from src.ui.receipts import ReceiptsWidget
from src.ui.reports import ReportsWidget
from src.ui.dashboard import DashboardWidget
from src.ui.service_requests import ServiceRequestsWidget
from src.ui.change_password_dialog import ChangePasswordDialog
from src.ui.user_management import UserManagementWidget
from src.ui.scanner_interface import ScannerWidget
from src.ui.archive_management import ArchiveManagementWidget
from src.ui.invoices import InvoicesWidget
from src.ui.rfq_quotations import RFQQuotationsWidget
from src.ui.equipment import EquipmentWidget
from src.ui.audit_logs import AuditLogsWidget

class UltraModernMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.export_manager = ExportImportManager(self.db)
        self.notification_manager = NotificationManager(self.db)
        self.notification_panel = None
        self.current_user = None
        self.colors = ULTRA_MODERN_COLORS
        self.user_management_window = None
        self.sidebar_buttons = []
        
        self.setStyleSheet(get_ultra_modern_stylesheet())
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("🚀 etusat approvisionnement - Ultra Modern Edition")
        self.setGeometry(50, 50, 1600, 950)
        self.setMinimumSize(1400, 850)
        
        central_widget = QWidget()
        central_widget.setStyleSheet(f"background-color: {self.colors['bg']};")
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header_frame = self.create_ultra_header()
        main_layout.addWidget(header_frame)
        
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        sidebar_frame = self.create_ultra_sidebar()
        content_layout.addWidget(sidebar_frame)
        
        main_content_container = QFrame()
        main_content_container.setStyleSheet(f"""
            QFrame {{
                background-color: {self.colors['bg']};
                border-radius: 0;
                padding: 20px;
            }}
        """)
        
        main_content_layout = QVBoxLayout(main_content_container)
        main_content_layout.setContentsMargins(25, 25, 25, 25)
        main_content_layout.setSpacing(20)
        
        self.page_title_label = QLabel("📊 Dashboard")
        self.page_title_label.setFont(QFont('Segoe UI', 28, QFont.Weight.ExtraBold))
        self.page_title_label.setStyleSheet(f"""
            color: {self.colors['text']};
            background: transparent;
            padding: 10px 0;
        """)
        main_content_layout.addWidget(self.page_title_label)
        
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {self.colors['primary']}, 
                stop:0.5 {self.colors['accent']},
                stop:1 transparent);
            min-height: 3px;
            border: none;
            border-radius: 1.5px;
        """)
        main_content_layout.addWidget(divider)
        
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("background: transparent; border: none;")
        
        self.dashboard_widget = DashboardWidget()
        self.suppliers_widget = SuppliersWidget()
        self.articles_widget = ArticlesWidget()
        self.purchase_requests_widget = PurchaseRequestsWidget()
        self.purchase_orders_widget = PurchaseOrdersWidget()
        self.receipts_widget = ReceiptsWidget()
        self.invoices_widget = InvoicesWidget()
        self.rfq_quotations_widget = RFQQuotationsWidget()
        self.service_requests_widget = ServiceRequestsWidget()
        self.equipment_widget = EquipmentWidget()
        self.scanner_widget = ScannerWidget()
        self.reports_widget = ReportsWidget()
        self.archive_widget = ArchiveManagementWidget()
        self.audit_logs_widget = AuditLogsWidget()
        self.user_management_widget = UserManagementWidget()
        
        self.stacked_widget.addWidget(self.wrap_in_card(self.dashboard_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.suppliers_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.articles_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.purchase_requests_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.purchase_orders_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.receipts_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.invoices_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.rfq_quotations_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.service_requests_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.equipment_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.scanner_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.reports_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.archive_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.audit_logs_widget))
        self.stacked_widget.addWidget(self.wrap_in_card(self.user_management_widget))
        
        main_content_layout.addWidget(self.stacked_widget, 1)
        
        content_layout.addWidget(main_content_container, 1)
        
        main_layout.addLayout(content_layout, 1)
        
        self.create_ultra_statusbar()
        self.create_ultra_menubar()
    
    def wrap_in_card(self, widget):
        container = QFrame()
        container.setObjectName("card")
        container.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 20px;
                padding: 25px;
                border: 1px solid {self.colors['border']};
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 30))
        container.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(widget)
        
        return container
    
    def create_ultra_header(self):
        header_frame = QFrame()
        header_frame.setObjectName("headerFrame")
        header_frame.setFixedHeight(110)
        header_frame.setStyleSheet(f"""
            QFrame#headerFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {self.colors['gradient_start']}, 
                    stop:1 {self.colors['gradient_end']});
                border: none;
                border-bottom: 4px solid {self.colors['primary']};
            }}
        """)
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(30, 20, 30, 20)
        
        title_container = QVBoxLayout()
        title_container.setSpacing(5)
        
        title_label = QLabel("🚀 ETUSAT APPROVISIONNEMENT")
        title_label.setObjectName("titleLabel")
        title_label.setFont(QFont('Segoe UI', 32, QFont.Weight.ExtraBold))
        title_label.setStyleSheet("""
            color: white;
            background: transparent;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        """)
        title_container.addWidget(title_label)
        
        subtitle_label = QLabel("Système de Gestion Ultra Moderne v2.1.1")
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setFont(QFont('Segoe UI', 13))
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.95); background: transparent;")
        title_container.addWidget(subtitle_label)
        
        header_layout.addLayout(title_container)
        header_layout.addStretch()
        
        user_info_frame = QFrame()
        user_info_frame.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 0.15);
                border-radius: 15px;
                padding: 15px 25px;
                border: 2px solid rgba(255, 255, 255, 0.3);
            }}
        """)
        
        user_layout = QVBoxLayout(user_info_frame)
        user_layout.setSpacing(3)
        
        user_icon_label = QLabel("👤 Utilisateur")
        user_icon_label.setFont(QFont('Segoe UI', 11))
        user_icon_label.setStyleSheet("color: rgba(255, 255, 255, 0.9); background: transparent;")
        user_layout.addWidget(user_icon_label)
        
        self.user_label = QLabel("Admin")
        self.user_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        self.user_label.setStyleSheet("color: white; background: transparent;")
        user_layout.addWidget(self.user_label)
        
        header_layout.addWidget(user_info_frame)
        
        return header_frame
    
    def create_ultra_sidebar(self):
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("sidebar")
        sidebar_frame.setFixedWidth(280)
        sidebar_frame.setStyleSheet(f"""
            QFrame#sidebar {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self.colors['sidebar']}, 
                    stop:1 #0F1419);
                border-right: 4px solid {self.colors['primary']};
            }}
        """)
        
        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sidebar_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        sidebar_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        sidebar_container = QWidget()
        sidebar_container.setStyleSheet("background: transparent;")
        sidebar_layout = QVBoxLayout(sidebar_container)
        sidebar_layout.setSpacing(6)
        sidebar_layout.setContentsMargins(15, 25, 15, 25)
        
        menu_title = QLabel("📋 NAVIGATION")
        menu_title.setFont(QFont('Segoe UI', 14, QFont.Weight.ExtraBold))
        menu_title.setStyleSheet(f"""
            color: {self.colors['primary_light']};
            background: transparent;
            padding: 10px 5px;
            letter-spacing: 1.5px;
        """)
        sidebar_layout.addWidget(menu_title)
        
        menu_divider = QFrame()
        menu_divider.setFrameShape(QFrame.Shape.HLine)
        menu_divider.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 transparent, 
                stop:0.5 {self.colors['primary']},
                stop:1 transparent);
            min-height: 2px;
            border: none;
            margin: 5px 0 15px 0;
        """)
        sidebar_layout.addWidget(menu_divider)
        
        menu_items = [
            ("📊", "Dashboard", 0),
            ("🏢", "Fournisseurs", 1),
            ("📦", "Articles", 2),
            ("📝", "Demandes d'Achat", 3),
            ("🛒", "Commandes", 4),
            ("📥", "Réceptions", 5),
            ("💼", "Factures", 6),
            ("💰", "Devis/Cotations", 7),
            ("🔧", "Demandes Service", 8),
            ("⚙️", "Équipements", 9),
            ("📷", "Scanner", 10),
            ("📊", "Rapports", 11),
            ("📁", "Archives", 12),
            ("📜", "Logs d'Audit", 13),
            ("👥", "Utilisateurs", 14),
        ]
        
        for icon, label, index in menu_items:
            btn = self.create_sidebar_button(icon, label, index)
            self.sidebar_buttons.append(btn)
            sidebar_layout.addWidget(btn)
        
        sidebar_layout.addStretch()
        
        logout_btn = QPushButton("🚪 Déconnexion")
        logout_btn.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        logout_btn.setMinimumHeight(50)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {self.colors['danger']}, 
                    stop:1 #D32F2F);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 15px;
                text-align: center;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #FF8A80, 
                    stop:1 {self.colors['danger']});
            }}
        """)
        logout_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(logout_btn)
        
        sidebar_scroll.setWidget(sidebar_container)
        
        main_sidebar_layout = QVBoxLayout(sidebar_frame)
        main_sidebar_layout.setContentsMargins(0, 0, 0, 0)
        main_sidebar_layout.addWidget(sidebar_scroll)
        
        return sidebar_frame
    
    def create_sidebar_button(self, icon, text, index):
        btn = QPushButton(f"{icon}  {text}")
        btn.setObjectName("sidebarBtn")
        btn.setFont(QFont('Segoe UI', 12, QFont.Weight.Medium))
        btn.setMinimumHeight(50)
        btn.setCheckable(True)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.switch_page(index, text))
        
        if index == 0:
            btn.setChecked(True)
        
        return btn
    
    def switch_page(self, index, title):
        for btn in self.sidebar_buttons:
            btn.setChecked(False)
        
        sender = self.sender()
        sender.setChecked(True)
        
        self.stacked_widget.setCurrentIndex(index)
        
        icons = {
            "Dashboard": "📊",
            "Fournisseurs": "🏢",
            "Articles": "📦",
            "Demandes d'Achat": "📝",
            "Commandes": "🛒",
            "Réceptions": "📥",
            "Factures": "💼",
            "Devis/Cotations": "💰",
            "Demandes Service": "🔧",
            "Équipements": "⚙️",
            "Scanner": "📷",
            "Rapports": "📊",
            "Archives": "📁",
            "Logs d'Audit": "📜",
            "Utilisateurs": "👥",
        }
        
        icon = icons.get(title, "📄")
        self.page_title_label.setText(f"{icon} {title}")
        
        self.animate_page_transition()
    
    def animate_page_transition(self):
        current_widget = self.stacked_widget.currentWidget()
        
        animation = QPropertyAnimation(current_widget, b"windowOpacity")
        animation.setDuration(300)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def create_ultra_menubar(self):
        menubar = self.menuBar()
        menubar.setFont(QFont('Segoe UI', 11, QFont.Weight.Medium))
        
        file_menu = menubar.addMenu("📁 Fichier")
        export_menu = file_menu.addMenu("💾 Exporter")
        import_menu = file_menu.addMenu("📂 Importer")
        
        export_menu.addAction("Fournisseurs").triggered.connect(
            lambda: self.export_manager.export_suppliers(self))
        export_menu.addAction("Articles").triggered.connect(
            lambda: self.export_manager.export_articles(self))
        export_menu.addAction("Toutes les données").triggered.connect(self.auto_backup)
        
        import_menu.addAction("Fournisseurs").triggered.connect(
            lambda: self.import_and_refresh(self.export_manager.import_suppliers))
        import_menu.addAction("Articles").triggered.connect(
            lambda: self.import_and_refresh(self.export_manager.import_articles))
        
        file_menu.addSeparator()
        file_menu.addAction("🚪 Quitter").triggered.connect(self.close)
        
        settings_menu = menubar.addMenu("⚙️ Paramètres")
        settings_menu.addAction("🔐 Changer mot de passe").triggered.connect(
            self.show_change_password_dialog)
        settings_menu.addAction("🎨 Thème").triggered.connect(self.show_theme_settings)
    
    def create_ultra_statusbar(self):
        statusbar = self.statusBar()
        statusbar.setFont(QFont('Segoe UI', 10))
        statusbar.showMessage("✅ Système prêt | Ultra Modern Edition")
        
        QTimer.singleShot(3000, lambda: statusbar.showMessage(
            f"👤 Connecté en tant que: {self.user_label.text()} | 🕐 Dernière mise à jour: maintenant"))
    
    def import_and_refresh(self, import_func):
        if import_func(self):
            if hasattr(self.suppliers_widget, 'load_data'):
                self.suppliers_widget.load_data()
            if hasattr(self.articles_widget, 'load_data'):
                self.articles_widget.load_data()
            QMessageBox.information(self, "✅ Succès", "Import réussi!")
    
    def auto_backup(self):
        try:
            if self.export_manager.auto_save():
                QMessageBox.information(self, "✅ Sauvegarde", 
                    "Sauvegarde automatique réussie!")
            else:
                QMessageBox.warning(self, "⚠️ Attention", 
                    "Sauvegarde terminée avec des erreurs.")
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Échec de la sauvegarde: {str(e)}")
    
    def show_change_password_dialog(self):
        dialog = ChangePasswordDialog(self.current_user, self.db, self)
        dialog.exec()
    
    def show_theme_settings(self):
        QMessageBox.information(self, "🎨 Thème", 
            "Vous utilisez le thème Ultra Modern!\n\nParamètres de thème à venir...")
    
    def closeEvent(self, event):
        reply = QMessageBox.question(
            self,
            '🚪 Confirmer la sortie',
            'Êtes-vous sûr de vouloir quitter?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()
