from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QStackedWidget, QLabel, QTableWidget, QTableWidgetItem, QMessageBox,
    QComboBox, QMenuBar, QMenu, QFrame, QToolBar
)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QIcon, QFont, QColor, QLinearGradient, QPalette, QTextDocument, QPixmap
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from src.utils.localization import translator, LANGUAGES
from src.utils.export_import import ExportImportManager
from src.utils.notifications import NotificationManager
from src.utils.print_service import PrintService
from src.utils.sound_service import SoundService
from src.database.db import Database
from src.ui.theme import MODERN_COLORS, get_menu_style, get_main_window_style, get_scrollbar_style, get_button_style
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
from src.ui.vehicles import VehiclesWidget
from src.ui.fuel_management import FuelManagementWidget
from src.ui.maintenance import MaintenanceWidget
from src.ui.tires import TiresWidget
from src.ui.stock_movements import StockMovementsWidget
from src.ui.stock_alert_banner import StockAlertBanner

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.export_manager = ExportImportManager(self.db)
        self.notification_manager = NotificationManager(self.db)
        self.print_service = PrintService(self)
        self.sound_service = SoundService()
        self.notification_panel = None
        self.current_user = None
        self.colors = MODERN_COLORS
        self.user_management_window = None

        self.setStyleSheet(get_main_window_style(self.colors))
        self.init_ui()
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        menubar.setStyleSheet(get_menu_style(self.colors))
        
        file_menu = menubar.addMenu("📁 File")
        export_menu = file_menu.addMenu("💾 Export")
        import_menu = file_menu.addMenu("📂 Import")
        
        export_suppliers_action = export_menu.addAction("Fournisseur")
        export_suppliers_action.triggered.connect(lambda: self.export_manager.export_suppliers(self))
        
        export_articles_action = export_menu.addAction("Articles")
        export_articles_action.triggered.connect(lambda: self.export_manager.export_articles(self))
        
        export_purchase_requests_action = export_menu.addAction("Purchase Requests")
        export_purchase_requests_action.triggered.connect(lambda: self.export_manager.export_purchase_requests(self))
        
        export_orders_action = export_menu.addAction("Orders")
        export_orders_action.triggered.connect(lambda: self.export_manager.export_orders(self))
        
        export_receipts_action = export_menu.addAction("Receipts")
        export_receipts_action.triggered.connect(lambda: self.export_manager.export_receipts(self))
        
        export_service_requests_action = export_menu.addAction("Service Requests")
        export_service_requests_action.triggered.connect(lambda: self.export_manager.export_service_requests(self))
        
        export_all_action = export_menu.addAction("📦 All Data (Auto Backup)")
        export_all_action.triggered.connect(lambda: self.auto_backup())
        
        import_suppliers_action = import_menu.addAction("Fournisseur")
        import_suppliers_action.triggered.connect(lambda: self.import_and_refresh(self.export_manager.import_suppliers))
        
        import_articles_action = import_menu.addAction("Articles")
        import_articles_action.triggered.connect(lambda: self.import_and_refresh(self.export_manager.import_articles))
        
        import_purchase_requests_action = import_menu.addAction("Purchase Requests")
        import_purchase_requests_action.triggered.connect(lambda: self.import_and_refresh(self.export_manager.import_purchase_requests))
        
        import_service_requests_action = import_menu.addAction("Service Requests")
        import_service_requests_action.triggered.connect(lambda: self.import_and_refresh(self.export_manager.import_service_requests))
        
        file_menu.addSeparator()

        exit_action = file_menu.addAction("🚪 Exit")
        exit_action.triggered.connect(self.close)

        # قائمة الطباعة - Print Menu
        print_menu = menubar.addMenu("🖨️ Print")

        print_suppliers_action = print_menu.addAction("📋 Fournisseur Report")
        print_suppliers_action.triggered.connect(lambda: self.print_service.print_supplier_report(self.db))

        print_articles_action = print_menu.addAction("📦 Articles Report")
        print_articles_action.triggered.connect(lambda: self.print_service.print_articles_report(self.db))

        print_orders_action = print_menu.addAction("🛒 Orders Report")
        print_orders_action.triggered.connect(lambda: self.print_service.print_orders_report(self.db))

        print_menu.addSeparator()

        pdf_suppliers_action = print_menu.addAction("📄 Export Fournisseur to PDF")
        pdf_suppliers_action.triggered.connect(self.export_suppliers_pdf)

        pdf_articles_action = print_menu.addAction("📄 Export Articles to PDF")
        pdf_articles_action.triggered.connect(self.export_articles_pdf)

        pdf_orders_action = print_menu.addAction("📄 Export Orders to PDF")
        pdf_orders_action.triggered.connect(self.export_orders_pdf)

        settings_menu = menubar.addMenu("⚙️ Settings")
        
        change_password_action = settings_menu.addAction("🔐 Change Password")
        change_password_action.triggered.connect(self.show_change_password_dialog)
        
        manage_users_action = settings_menu.addAction("👥 Manage Users")
        manage_users_action.triggered.connect(self.show_user_management)
        
        help_menu = menubar.addMenu("❓ Help")
        
        about_action = help_menu.addAction("ℹ️ About")
        about_action.triggered.connect(self.show_about)
    
    def import_and_refresh(self, import_func):
        if import_func(self):
            self.suppliers_widget.load_data() if hasattr(self.suppliers_widget, 'load_data') else None
            self.articles_widget.load_data() if hasattr(self.articles_widget, 'load_data') else None
            self.purchase_requests_widget.load_data() if hasattr(self.purchase_requests_widget, 'load_data') else None
            self.service_requests_widget.load_data() if hasattr(self.service_requests_widget, 'load_data') else None
    
    def auto_backup(self):
        try:
            from PyQt6.QtWidgets import QMessageBox
            if self.export_manager.auto_save():
                QMessageBox.information(self, translator.translate('export'),
                    '✅ Auto backup completed successfully!\n\nAll data has been exported to backups folder.')
            else:
                QMessageBox.warning(self, translator.translate('export'),
                    '⚠️ Auto backup completed with some errors.')
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Auto backup failed: {str(e)}')

    def export_suppliers_pdf(self):
        """تصدير تقرير الموردين إلى PDF"""
        suppliers = self.db.get_fournisseurs(actif_only=False)
        headers = ['الرقم', 'الاسم', 'العنوان', 'الهاتف', 'البريد الإلكتروني', 'جهة الاتصال', 'نشط']
        data = []
        for supplier in suppliers:
            data.append([
                supplier['id'],
                supplier['nom'],
                supplier['adresse'] or '-',
                supplier['telephone'] or '-',
                supplier['email'] or '-',
                supplier['contact_person'] or '-',
                'نعم' if supplier['actif'] else 'لا'
            ])
        self.print_service.export_to_pdf("تقرير الموردين - Fournisseur Report", headers, data)

    def export_articles_pdf(self):
        """تصدير تقرير المواد إلى PDF"""
        articles = self.db.get_articles(actif_only=False)
        headers = [
            translator.translate('code'),
            translator.translate('name'),
            translator.translate('unit'),
            translator.translate('current_stock'),
            translator.translate('min_stock'),
            translator.translate('max_stock'),
            translator.translate('unit_price'),
            translator.translate('price_total'),
            translator.translate('supplier')
        ]
        data = []
        total_value = 0

        for article in articles:
            try:
                prix_unitaire = float(article['prix_unitaire'] or 0)
            except Exception:
                prix_unitaire = 0.0
            try:
                stock_actuel = float(article['stock_actuel'] or 0)
            except Exception:
                stock_actuel = 0.0
            prix_total = prix_unitaire * stock_actuel
            total_value += prix_total

            data.append([
                article['code'],
                article['nom'],
                article['unite'],
                stock_actuel,
                article['stock_min'],
                article['stock_max'],
                    format_currency(prix_unitaire),
                    format_currency(prix_total),
                article['fournisseur_nom'] or '-'
            ])

        # إضافة صف الإجمالي
        data.append([
            '',
            '',
            '',
            '',
            '',
            '',
            '<b>الإجمالي / Total:</b>',
            f"<b>{total_value:.2f} DZD</b>",
            ''
        ])

        self.print_service.export_to_pdf("تقرير المواد - Articles Report", headers, data)

    def export_orders_pdf(self):
        """تصدير تقرير أوامر الشراء إلى PDF"""
        orders = self.db.get_bons_commande()
        headers = ['الرقم', 'المورد', 'التاريخ', 'تاريخ التسليم', 'الحالة', 'المبلغ الإجمالي']
        data = []
        for order in orders:
            data.append([
                order['id'],
                order['fournisseur_nom'],
                order['date_commande'],
                order['date_livraison_prevue'] or '-',
                order['statut'],
                f"{order['total']:.2f} {order.get('devise', 'DZD')}"
            ])
        self.print_service.export_to_pdf("تقرير أوامر الشراء - Purchase Orders Report", headers, data)
    
    def init_ui(self):
        self.setWindowTitle(translator.translate('title'))
        self.setGeometry(100, 100, 1500, 950)
        self.setMinimumSize(1200, 800)
        
        central_widget = QWidget()
        central_widget.setStyleSheet(f"background-color: {self.colors['bg']};")
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header_frame = self.create_header()
        main_layout.addWidget(header_frame)
        
        # لافتة تنبيه نفاد المخزون
        self.stock_alert_banner = StockAlertBanner()
        self.stock_alert_banner.view_details_clicked.connect(lambda: self.show_page(2))  # صفحة المواد
        main_layout.addWidget(self.stock_alert_banner)
        
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        from PyQt6.QtWidgets import QScrollArea
        
        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sidebar_scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {self.colors['sidebar_bg']};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {self.colors['sidebar_bg']};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {self.colors['primary']};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        sidebar_widget = QWidget()
        self.sidebar_layout = QVBoxLayout(sidebar_widget)
        self.sidebar_layout.setSpacing(5)
        self.sidebar_layout.setContentsMargins(15, 20, 15, 20)
        
        menu_title = QLabel("📋 NAVIGATION")
        menu_title.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        menu_title.setStyleSheet(f"color: {self.colors['primary']};")
        self.sidebar_layout.addWidget(menu_title)
        
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet(f"border-bottom: 2px solid {self.colors['border_light']};")
        self.sidebar_layout.addWidget(divider)
        
        self.sidebar_layout.addSpacing(10)
        
        lang_label = QLabel("🌍 " + translator.translate('settings'))
        lang_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        lang_label.setStyleSheet(f"color: {self.colors['sidebar_fg']};")
        self.sidebar_layout.addWidget(lang_label)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(list(LANGUAGES.values()))
        # Set default language to French (index 1: AR=0, FR=1, EN=2)
        self.language_combo.setCurrentIndex(1)
        self.language_combo.currentIndexChanged.connect(self.change_language)
        self.language_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {self.colors['sidebar_bg']};
                color: white;
                border: 2px solid {self.colors['primary']};
                border-radius: 8px;
                padding: 8px 12px;
                font-weight: 600;
            }}
            QComboBox:hover {{
                background-color: rgba(99, 102, 241, 0.2);
                border-color: white;
            }}
            QComboBox::drop-down {{
                border: none;
                color: white;
            }}
            QComboBox QAbstractItemView {{
                background-color: {self.colors['sidebar_bg']};
                color: white;
                selection-background-color: {self.colors['primary']};
                border: 2px solid {self.colors['primary']};
                border-radius: 8px;
            }}
        """)
        self.sidebar_layout.addWidget(self.language_combo)
        
        self.sidebar_layout.addSpacing(15)
        
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(f"background-color: {self.colors['bg']};")
        
        self.dashboard_widget = DashboardWidget(self.db)
        self.suppliers_widget = SuppliersWidget(self.db)
        self.articles_widget = ArticlesWidget(self.db)
        self.purchase_requests_widget = PurchaseRequestsWidget(self.db)
        self.service_requests_widget = ServiceRequestsWidget(self.db)
        self.purchase_orders_widget = PurchaseOrdersWidget(self.db)
        self.receipts_widget = ReceiptsWidget(self.db)
        self.reports_widget = ReportsWidget(self.db)
        self.scanner_widget = ScannerWidget(self.db, self.current_user or {})
        self.archive_widget = ArchiveManagementWidget(self.db, self.current_user or {})
        self.invoices_widget = InvoicesWidget(self.db)
        self.rfq_widget = RFQQuotationsWidget(self.db, self.current_user or {})
        self.equipment_widget = EquipmentWidget(self.db, self.current_user or {})
        self.audit_widget = AuditLogsWidget(self.db, self.current_user or {})
        self.vehicles_widget = VehiclesWidget()
        self.fuel_widget = FuelManagementWidget()
        self.maintenance_widget = MaintenanceWidget()
        self.tires_widget = TiresWidget()
        self.stock_movements_widget = StockMovementsWidget(self.db)
        
        # Connect stock movements signal to refresh articles and check low stock
        self.stock_movements_widget.stock_updated.connect(self.articles_widget.load_data)
        self.stock_movements_widget.stock_updated.connect(self.check_low_stock)
        
        # Connect articles low stock signal
        self.articles_widget.low_stock_updated.connect(self.check_low_stock)
        
        self.stacked_widget.addWidget(self.dashboard_widget)
        self.stacked_widget.addWidget(self.suppliers_widget)
        self.stacked_widget.addWidget(self.articles_widget)
        self.stacked_widget.addWidget(self.purchase_requests_widget)
        self.stacked_widget.addWidget(self.service_requests_widget)
        self.stacked_widget.addWidget(self.purchase_orders_widget)
        self.stacked_widget.addWidget(self.receipts_widget)
        self.stacked_widget.addWidget(self.reports_widget)
        self.stacked_widget.addWidget(self.invoices_widget)
        self.stacked_widget.addWidget(self.rfq_widget)
        self.stacked_widget.addWidget(self.scanner_widget)
        self.stacked_widget.addWidget(self.archive_widget)
        self.stacked_widget.addWidget(self.equipment_widget)
        self.stacked_widget.addWidget(self.audit_widget)
        self.stacked_widget.addWidget(self.vehicles_widget)
        self.stacked_widget.addWidget(self.fuel_widget)
        self.stacked_widget.addWidget(self.maintenance_widget)
        self.stacked_widget.addWidget(self.tires_widget)
        self.stacked_widget.addWidget(self.stock_movements_widget)
        
        menu_groups = [
            {
                "title": "📊 PRINCIPAL",
                "items": [
                    ("📊 Dashboard", 0),
                ]
            },
            {
                "title": "🚌 GESTION FLOTTE",
                "items": [
                    ("🚌 Vehicles", 14),
                    ("⛽ Refueling", 15),
                    ("🔧 Maintenance", 16),
                    ("🛞 Tires", 17),
                ]
            },
            {
                "title": "📦 GESTION STOCK",
                "items": [
                    ("🏢 Fournisseur", 1),
                    ("📦 Articles", 2),
                    ("↔️ Stock Movements", 18),
                    ("🔩 Equipment", 12),
                ]
            },
            {
                "title": "🛒 ACHATS",
                "items": [
                    ("📋 Purchase Requests", 3),
                    ("🔧 Service Requests", 4),
                    ("📊 RFQ", 9),
                    ("🛒 Purchase Orders", 5),
                    ("📥 Receipts", 6),
                    ("💰 Invoices", 8),
                ]
            },
            {
                "title": "📈 RAPPORTS & ADMIN",
                "items": [
                    ("📈 Reports", 7),
                    ("📄 Scanner", 10),
                    ("🗂️ Archive", 11),
                    ("📋 Audit", 13),
                ]
            },
        ]
        
        self.nav_buttons = {}
        
        for group in menu_groups:
            group_label = QLabel(group["title"])
            group_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
            group_label.setStyleSheet(f"""
                color: #9CA3AF;
                padding: 16px 16px 8px 16px;
                background-color: transparent;
                font-weight: 700;
                letter-spacing: 0.5px;
            """)
            self.sidebar_layout.addWidget(group_label)
            
            for text, index in group["items"]:
                btn = QPushButton(text)
                btn.setMinimumHeight(45)
                btn.setCheckable(True)  # Make button checkable for active state
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked, idx=index: self.show_page(idx))
                
                # Enhanced sidebar style with better text visibility
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: transparent;
                        color: #1F2937;
                        border: none;
                        border-left: 3px solid transparent;
                        border-radius: 8px;
                        padding: 12px 16px;
                        text-align: left;
                        font-family: 'Segoe UI', sans-serif;
                        font-size: 14px;
                        font-weight: 600;
                        margin: 2px 8px;
                    }}
                    QPushButton:hover {{
                        background-color: {self.colors['sidebar_hover']};
                        color: #111827;
                        border-left-color: {self.colors['primary_light']};
                    }}
                    QPushButton:pressed {{
                        background-color: {self.colors['primary']};
                        color: #FFFFFF;
                        border-left-color: {self.colors['secondary']};
                    }}
                    QPushButton:checked {{
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 {self.colors['primary']}, stop:1 {self.colors['secondary']});
                        color: #FFFFFF;
                        font-weight: 700;
                        font-size: 14px;
                        border-left-color: {self.colors['secondary']};
                    }}
                    QPushButton:checked:hover {{
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 {self.colors['primary_dark']}, stop:1 {self.colors['secondary_dark']});
                        color: #FFFFFF;
                    }}
                """)
                self.sidebar_layout.addWidget(btn)
                self.nav_buttons[index] = btn
            
            self.sidebar_layout.addSpacing(8)
        
        self.sidebar_layout.addStretch()
        
        exit_btn = QPushButton("🚪 " + translator.translate('logout'))
        exit_btn.setObjectName("logout")
        exit_btn.setMinimumHeight(48)
        exit_btn.setCursor(Qt.PointingHandCursor)
        exit_btn.clicked.connect(self.close)
        exit_btn.setStyleSheet(get_button_style('danger', self.colors, 'large'))
        self.sidebar_layout.addWidget(exit_btn)
        
        sidebar_scroll.setWidget(sidebar_widget)
        sidebar_scroll.setMaximumWidth(270)
        
        content_layout.addWidget(sidebar_scroll, 0)
        content_layout.addWidget(self.stacked_widget, 1)
        
        content_widget = QWidget()
        content_widget.setLayout(content_layout)
        main_layout.addWidget(content_widget, 1)
        
        self.create_menu_bar()
        self.create_status_bar()
        self.show_page(0)
        self.setStyle()
        
        self.alert_timer = QTimer()
        self.alert_timer.timeout.connect(self.update_alert_badge)
        self.alert_timer.start(30000)
        
        self.load_sound_settings()
        self.update_alert_badge()
    
    def create_status_bar(self):
        status_bar = self.statusBar()
        status_bar.setStyleSheet(f"""
            QStatusBar {{
                background-color: {self.colors['bg_light']};
                color: {self.colors['fg']};
                border-top: 2px solid {self.colors['primary']};
                padding: 5px;
                font-size: 10px;
            }}
        """)
        
        copyright_label = QLabel("© 2025 ETUSAT - Tous droits réservés")
        status_bar.addPermanentWidget(copyright_label)
        
        separator1 = QLabel("|")
        status_bar.addPermanentWidget(separator1)
        
        phone_label = QLabel("📞 043-61-05-58")
        status_bar.addPermanentWidget(phone_label)
        
        separator2 = QLabel("|")
        status_bar.addPermanentWidget(separator2)
        
        email_label = QLabel("📧 etusatcontact@gmail.com")
        status_bar.addPermanentWidget(email_label)
        
        separator3 = QLabel("|")
        status_bar.addPermanentWidget(separator3)
        
        developer_label = QLabel("👨‍💻 M. Benabderrahmane Mouateze")
        status_bar.addPermanentWidget(developer_label)
        
        status_bar.showMessage("Prêt")
    
    def show_print_options(self):
        current_widget = self.stacked_widget.currentWidget()
        if current_widget:
            self.print_current_page(current_widget)
    
    def print_current_page(self, widget):
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            dialog = QPrintDialog(printer, self)
            
            if dialog.exec() == QPrintDialog.Accepted:
                QMessageBox.information(self, translator.translate('print'), 
                                      translator.translate('print_success'))
        except Exception as e:
            QMessageBox.critical(self, translator.translate('print'), 
                               f"{translator.translate('print_error')}: {str(e)}")
    
    def show_notifications(self):
        from src.ui.notifications_panel import NotificationPanel
        
        if self.notification_panel is None or not self.notification_panel.isVisible():
            self.notification_panel = NotificationPanel(self.notification_manager)
            self.notification_panel.show()
        else:
            self.notification_panel.raise_()
            self.notification_panel.activateWindow()
    
    def update_alert_badge(self):
        unread_count = self.notification_manager.get_unread_count()
        if unread_count > 0:
            self.unread_badge.setText(str(unread_count))
            self.unread_badge.show()
            # تشغيل صوت تنبيه للتنبيهات الجديدة
            self.sound_service.play_notification()
        else:
            self.unread_badge.hide()
        
        # فحص المخزون المنخفض
        self.check_low_stock()
    
    def check_low_stock(self):
        """فحص المواد منخفضة المخزون"""
        try:
            low_stock_items = self.db.get_low_stock_items()
            self.stock_alert_banner.update_alert(low_stock_items)
            
            # تشغيل صوت تنبيه إذا كان هناك مواد منخفضة
            if len(low_stock_items) > 0:
                self.sound_service.play_low_stock_alert()
        except Exception as e:
            print(f"Error checking low stock: {e}")
    
    def toggle_sound(self):
        """تبديل حالة الصوت"""
        current_state = self.sound_service.is_enabled()
        self.sound_service.set_enabled(not current_state)
        
        if self.sound_service.is_enabled():
            self.sound_btn.setText("🔊")
            self.sound_btn.setToolTip("Sound ON - Click to disable")
            self.sound_service.play_success()
        else:
            self.sound_btn.setText("🔇")
            self.sound_btn.setToolTip("Sound OFF - Click to enable")
        
        # حفظ الإعداد
        try:
            import json
            import os
            from pathlib import Path
            
            appdata = os.getenv('APPDATA')
            if appdata:
                settings_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT'
            else:
                settings_dir = Path.home() / '.ETUSAT_APPROVISIONNEMENT'
            
            settings_dir.mkdir(parents=True, exist_ok=True)
            settings_file = settings_dir / 'settings.json'
            
            settings = {}
            if settings_file.exists():
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
            
            settings['sound_enabled'] = self.sound_service.is_enabled()
            # حفظ اللغة الحالية
            try:
                settings['language'] = translator.get_language_code()
            except Exception:
                pass
            
            with open(settings_file, 'w') as f:
                json.dump(settings, f)
        except Exception as e:
            print(f"Error saving sound settings: {e}")
    
    def load_sound_settings(self):
        """تحميل إعدادات الصوت"""
        try:
            import json
            import os
            from pathlib import Path
            
            appdata = os.getenv('APPDATA')
            if appdata:
                settings_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT'
            else:
                settings_dir = Path.home() / '.ETUSAT_APPROVISIONNEMENT'
            
            settings_file = settings_dir / 'settings.json'
            
            if settings_file.exists():
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
                
                sound_enabled = settings.get('sound_enabled', True)
                self.sound_service.set_enabled(sound_enabled)
                # Load saved language setting if present
                try:
                    language = settings.get('language')
                    if language and language in LANGUAGES:
                        translator.set_language(language)
                        languages = list(LANGUAGES.keys())
                        index = languages.index(language)
                        # Ensure combo exists and set index
                        if hasattr(self, 'language_combo'):
                            self.language_combo.setCurrentIndex(index)
                except Exception:
                    pass
                
                if sound_enabled:
                    self.sound_btn.setText("🔊")
                    self.sound_btn.setToolTip("Sound ON - Click to disable")
                else:
                    self.sound_btn.setText("🔇")
                    self.sound_btn.setToolTip("Sound OFF - Click to enable")
        except Exception as e:
            print(f"Error loading sound settings: {e}")
    
    def create_header(self):
        header = QFrame()
        header.setMaximumHeight(90)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                          stop:0 {self.colors['gradient_start']}, 
                                          stop:1 {self.colors['gradient_end']});
                border-bottom: 3px solid {self.colors['primary_dark']};
            }}
        """)
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 15, 30, 15)
        header_layout.setSpacing(20)
        
        title_label = QLabel("📊 " + translator.translate('title'))
        title_label.setFont(QFont('Segoe UI', 20, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: white;")
        header_layout.addWidget(title_label)
        
        subtitle_label = QLabel("v2.1.1 - etusat approvisionnement")
        subtitle_label.setFont(QFont('Segoe UI', 10))
        subtitle_label.setStyleSheet(f"color: rgba(255, 255, 255, 0.9);")
        header_layout.addWidget(subtitle_label, 1)
        
        if self.current_user:
            user_info = QLabel(f"👤 {self.current_user.get('full_name', 'User')} ({self.current_user.get('role', 'user')})")
            user_info.setFont(QFont('Segoe UI', 9))
            user_info.setStyleSheet(f"color: rgba(255, 255, 255, 0.8); margin-right: 15px;")
            header_layout.addWidget(user_info)
        
        print_btn = QPushButton("🖨️ " + translator.translate('print'))
        print_btn.setMaximumWidth(120)
        print_btn.setMaximumHeight(40)
        print_btn.setCursor(Qt.PointingHandCursor)
        print_btn.clicked.connect(self.show_print_options)
        print_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.15);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 8px 12px;
                font-weight: 600;
                font-family: 'Segoe UI', sans-serif;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.25);
                border-color: white;
            }}
            QPushButton:pressed {{
                background-color: rgba(255, 255, 255, 0.35);
            }}
        """)
        header_layout.addWidget(print_btn)
        
        # Sound toggle button
        self.sound_btn = QPushButton("🔊")
        self.sound_btn.setMaximumWidth(50)
        self.sound_btn.setMaximumHeight(40)
        self.sound_btn.setFont(QFont('Segoe UI', 14))
        self.sound_btn.setCursor(Qt.PointingHandCursor)
        self.sound_btn.clicked.connect(self.toggle_sound)
        self.sound_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.15);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 4px;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.25);
                border-color: white;
            }}
            QPushButton:pressed {{
                background-color: rgba(255, 255, 255, 0.35);
            }}
        """)
        self.sound_btn.setToolTip("Toggle sound notifications")
        header_layout.addWidget(self.sound_btn)
        
        self.alert_btn = QPushButton("🔔")
        self.alert_btn.setMaximumWidth(50)
        self.alert_btn.setMaximumHeight(40)
        self.alert_btn.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        self.alert_btn.setCursor(Qt.PointingHandCursor)
        self.alert_btn.clicked.connect(self.show_notifications)
        self.alert_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 2px solid rgba(255, 255, 255, 0.5);
                border-radius: 6px;
                padding: 4px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.3);
                border-color: white;
            }}
            QPushButton:pressed {{
                background-color: rgba(255, 255, 255, 0.4);
            }}
        """)
        self.alert_btn.setToolTip("View notifications and alerts")
        header_layout.addWidget(self.alert_btn)
        
        self.unread_badge = QLabel("0")
        self.unread_badge.setFont(QFont('Segoe UI', 8, QFont.Weight.Bold))
        self.unread_badge.setStyleSheet("""
            QLabel {
                background-color: #ef4444;
                color: white;
                border-radius: 8px;
                padding: 2px 4px;
                min-width: 16px;
                text-align: center;
            }
        """)
        self.unread_badge.setMaximumSize(20, 20)
        self.unread_badge.hide()
        header_layout.addWidget(self.unread_badge)
        
        return header
    
    def show_page(self, index):
        self.stacked_widget.setCurrentIndex(index)
    
    def toggle_submenu(self, index):
        if index in self.submenu_buttons:
            is_expanded = self.submenu_expanded.get(index, False)
            self.submenu_expanded[index] = not is_expanded
            
            for sub_btn, _ in self.submenu_buttons[index]:
                if self.submenu_expanded[index]:
                    sub_btn.show()
                else:
                    sub_btn.hide()
            
            btn = self.nav_buttons[index]
            btn_text = btn.text().split(" ", 1)
            emoji = btn_text[0]
            label = btn_text[1] if len(btn_text) > 1 else ""
            
            if self.submenu_expanded[index]:
                btn.setText(f"{emoji} ▼ {label}")
            else:
                btn.setText(f"{emoji} {label}")
    
    def change_language(self, index):
        languages = list(LANGUAGES.keys())
        new_language = languages[index]
        translator.set_language(new_language)
        self.refresh_ui()
        # Save selected language to settings.json
        try:
            import json
            import os
            from pathlib import Path
            appdata = os.getenv('APPDATA')
            if appdata:
                settings_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT'
            else:
                settings_dir = Path.home() / '.ETUSAT_APPROVISIONNEMENT'
            settings_dir.mkdir(parents=True, exist_ok=True)
            settings_file = settings_dir / 'settings.json'
            settings = {}
            if settings_file.exists():
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
            settings['language'] = translator.get_language_code()
            with open(settings_file, 'w') as f:
                json.dump(settings, f)
        except Exception:
            pass
    
    def refresh_ui(self):
        self.setWindowTitle(translator.translate('title'))
        
        # Rebuild the entire sidebar menu with translated text
        # Clear existing layout
        for i in reversed(range(self.sidebar_layout.count())): 
            widget = self.sidebar_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)
        
        # Recreate menu with translations
        menu_groups = [
            {
                "title": f"📊 {translator.translate('main').upper()}",
                "items": [
                    (f"📊 {translator.translate('dashboard')}", 0),
                ]
            },
            {
                "title": f"🚌 {translator.translate('fleet_management').upper()}",
                "items": [
                    (f"🚌 {translator.translate('vehicles')}", 14),
                    (f"⛽ {translator.translate('refueling')}", 15),
                    (f"🔧 {translator.translate('maintenance')}", 16),
                    (f"🛞 {translator.translate('tires')}", 17),
                ]
            },
            {
                "title": f"📦 {translator.translate('stock_management').upper()}",
                "items": [
                    (f"🏢 {translator.translate('suppliers')}", 1),
                    (f"📦 {translator.translate('articles')}", 2),
                    (f"🔩 {translator.translate('equipment')}", 12),
                ]
            },
            {
                "title": f"🛒 {translator.translate('purchases').upper()}",
                "items": [
                    (f"📋 {translator.translate('purchase_requests')}", 3),
                    (f"🔧 {translator.translate('service_requests')}", 4),
                    (f"📊 {translator.translate('rfq')}", 9),
                    (f"🛒 {translator.translate('purchase_orders')}", 5),
                    (f"📥 {translator.translate('receipts')}", 6),
                    (f"💰 {translator.translate('invoices')}", 8),
                ]
            },
            {
                "title": f"📈 {translator.translate('reports_admin').upper()}",
                "items": [
                    (f"📈 {translator.translate('reports')}", 7),
                    (f"📄 {translator.translate('scanner')}", 10),
                    (f"🗂️ {translator.translate('archive')}", 11),
                    (f"📋 {translator.translate('audit')}", 13),
                ]
            },
        ]
        
        self.nav_buttons = {}
        
        for group in menu_groups:
            group_label = QLabel(group["title"])
            group_label.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
            group_label.setStyleSheet(f"""
                color: {self.colors['fg_lighter']};
                padding: 12px 8px 5px 8px;
                background-color: transparent;
            """)
            self.sidebar_layout.addWidget(group_label)
            
            for text, index in group["items"]:
                btn = QPushButton(text)
                btn.setMinimumHeight(42)
                btn.setMaximumHeight(42)
                btn.setFont(QFont('Segoe UI', 11, QFont.Weight.Medium))
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked, idx=index: self.show_page(idx))
                
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {self.colors['sidebar_bg']};
                        color: {self.colors['sidebar_fg']};
                        border: none;
                        border-left: 4px solid transparent;
                        border-radius: 8px;
                        padding: 10px 16px;
                        text-align: left;
                        font-weight: 600;
                        transition: all 0.3s ease;
                    }}
                    QPushButton:hover {{
                        background-color: rgba(99, 102, 241, 0.15);
                        border-left-color: {self.colors['primary']};
                        color: {self.colors['primary']};
                    }}
                    QPushButton:pressed {{
                        background-color: {self.colors['primary']};
                        color: white;
                    }}
                """)
                
                self.sidebar_layout.addWidget(btn)
                self.nav_buttons[index] = btn
        
        self.sidebar_layout.addStretch()
        
        # Refresh all widget UIs
        self.dashboard_widget.refresh_ui()
        self.suppliers_widget.refresh_ui()
        self.articles_widget.refresh_ui()
        self.purchase_requests_widget.refresh_ui()
        self.purchase_orders_widget.refresh_ui()
        self.receipts_widget.refresh_ui()
        self.reports_widget.refresh_ui()
        self.service_requests_widget.refresh_ui()
        
        # Refresh new widgets if they have refresh_ui method
        if hasattr(self.invoices_widget, 'refresh_ui'):
            self.invoices_widget.refresh_ui()
        if hasattr(self.rfq_widget, 'refresh_ui'):
            self.rfq_widget.refresh_ui()
        if hasattr(self.scanner_widget, 'refresh_ui'):
            self.scanner_widget.refresh_ui()
        if hasattr(self.archive_widget, 'refresh_ui'):
            self.archive_widget.refresh_ui()
        if hasattr(self.equipment_widget, 'refresh_ui'):
            self.equipment_widget.refresh_ui()
        if hasattr(self.audit_widget, 'refresh_ui'):
            self.audit_widget.refresh_ui()
        if hasattr(self.vehicles_widget, 'refresh_ui'):
            self.vehicles_widget.refresh_ui()
        if hasattr(self.fuel_widget, 'refresh_ui'):
            self.fuel_widget.refresh_ui()
        if hasattr(self.maintenance_widget, 'refresh_ui'):
            self.maintenance_widget.refresh_ui()
        if hasattr(self.tires_widget, 'refresh_ui'):
            self.tires_widget.refresh_ui()
    
    def show_page(self, index):
        """Switch to page and update navigation button checked states"""
        self.stacked_widget.setCurrentIndex(index)
        # Update button states - check only the active button
        for btn_index, btn in self.nav_buttons.items():
            btn.setChecked(btn_index == index)
    
    def setStyle(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {self.colors['bg']};
            }}
            
            QLabel {{
                color: {self.colors['fg']};
            }}
            
            QComboBox {{
                background-color: {self.colors['bg_light']};
                color: {self.colors['fg']};
                border: 2px solid {self.colors['border']};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 11px;
                min-width: 140px;
                font-weight: 500;
            }}
            QComboBox:hover {{
                border-color: {self.colors['primary']};
                background-color: rgba(99, 102, 241, 0.05);
            }}
            QComboBox:focus {{
                border-color: {self.colors['primary']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {self.colors['bg_light']};
                color: {self.colors['fg']};
                selection-background-color: {self.colors['primary']};
                border: 2px solid {self.colors['border']};
                border-radius: 8px;
            }}
            
            QTableWidget {{
                background-color: {self.colors['bg_light']};
                gridline-color: {self.colors['border_light']};
                border: 2px solid {self.colors['border_light']};
                border-radius: 8px;
                selection-background-color: {self.colors['primary_light']};
                selection-color: {self.colors['primary']};
                font-size: 11px;
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {self.colors['border_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {self.colors['primary_light']};
                color: {self.colors['primary']};
                font-weight: 500;
            }}
            
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {self.colors['primary_light']},
                                          stop:1 rgba(99, 102, 241, 0.08));
                color: {self.colors['primary']};
                padding: 12px;
                border: none;
                border-bottom: 2px solid {self.colors['primary']};
                font-weight: 600;
                font-size: 12px;
            }}
            
            QDialog {{
                background-color: {self.colors['bg']};
                border-radius: 12px;
            }}
            
            QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox {{
                padding: 10px;
                border: 2px solid {self.colors['border']};
                border-radius: 8px;
                font-size: 12px;
                background-color: {self.colors['bg_light']};
                color: {self.colors['fg']};
                selection-background-color: {self.colors['primary_light']};
            }}
            QLineEdit:hover, QTextEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover {{
                border-color: {self.colors['primary']};
            }}
            QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
                border: 2px solid {self.colors['primary']};
                background-color: {self.colors['bg_light']};
            }}
            
            QScrollBar:vertical {{
                background-color: {self.colors['border_light']};
                width: 12px;
                border-radius: 6px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {self.colors['primary']};
                border-radius: 6px;
                min-height: 30px;
                margin: 2px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {self.colors['primary_dark']};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                border: none;
                background: none;
            }}
            
            QFrame {{
                background-color: {self.colors['bg_light']};
            }}
            QFrame[frameShape="4"] {{
                border-bottom: 2px solid {self.colors['border_light']};
            }}
            
            QPushButton {{
                border-radius: 8px;
                font-weight: 600;
                padding: 8px 16px;
            }}
        """)
    
    def show_change_password_dialog(self):
        if not self.current_user:
            QMessageBox.warning(self, "Error", "No user logged in!")
            return
        
        dialog = ChangePasswordDialog(self.current_user.get('username', 'admin'), self)
        dialog.exec()
    
    def show_user_management(self):
        try:
            if self.current_user and self.current_user.get('role') != 'admin':
                QMessageBox.warning(self, "Access Denied", "Only administrators can manage users!")
                return
            
            if self.user_management_window and self.user_management_window.isVisible():
                self.user_management_window.raise_()
                self.user_management_window.activateWindow()
            else:
                self.user_management_window = UserManagementWidget(self.db)
                self.user_management_window.setGeometry(100, 100, 1000, 650)
                self.user_management_window.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open User Management:\n{str(e)}")
    
    def show_about(self):
        about_text = f"""
        <div style='text-align: center;'>
            <h2 style='color: {self.colors['primary']};'>📊 etusat approvisionnement</h2>
            <p><b>Version 2.1.1</b></p>
            <p>Système de Gestion des Approvisionnements et Flotte</p>
            <hr>
            <p style='color: {self.colors['primary']};'><b>© 2025 ETUSAT - Tous droits réservés</b></p>
            <p>📞 <b>Téléphone:</b> 043-61-05-58</p>
            <p>📧 <b>Email:</b> etusatcontact@gmail.com</p>
            <hr>
            <p>👨‍💻 <b>Développé par:</b></p>
            <p>M. Benabderrahmane Mouateze</p>
            <hr>
            <p style='font-size: 10px; color: {self.colors['fg_light']};'>
            Ce logiciel est conçu pour la gestion complète des approvisionnements,<br>
            du parc de véhicules, du carburant, de la maintenance et des pneumatiques.
            </p>
        </div>
        """
        
        msg = QMessageBox(self)
        msg.setWindowTitle("À propos")
        msg.setTextFormat(Qt.RichText)
        msg.setText(about_text)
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
                msg.setIconPixmap(QPixmap(logo_path).scaled(
                    100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        except Exception:
            pass  # Continue without logo if not found
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: white;
            }}
            QLabel {{
                color: {self.colors['fg']};
            }}
        """)
        msg.exec()
    
    def closeEvent(self, event):
        try:
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(self, 'Save Data Before Closing',
                'Would you like to create a backup of all data before closing?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes)
            
            if reply == QMessageBox.StandardButton.Yes:
                self.export_manager.auto_save()
                QMessageBox.information(self, 'Backup Complete', 
                    'Data has been backed up successfully!')
            
            event.accept()
        except Exception as e:
            event.accept()
