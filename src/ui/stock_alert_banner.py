from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QFrame
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont

class StockAlertBanner(QWidget):
    view_details_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.low_stock_count = 0
        self.init_ui()
        self.hide()  # مخفي افتراضياً
    
    def init_ui(self):
        self.setFixedHeight(60)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ef4444, stop:1 #dc2626);
                border: none;
                border-radius: 8px;
                margin: 5px;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(15)
        
        # أيقونة التحذير
        warning_icon = QLabel("⚠️")
        warning_icon.setFont(QFont('Segoe UI', 24))
        layout.addWidget(warning_icon)
        
        # نص التنبيه
        self.alert_text = QLabel()
        self.alert_text.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        self.alert_text.setStyleSheet("color: white;")
        layout.addWidget(self.alert_text, 1)
        
        # زر عرض التفاصيل
        self.view_btn = QPushButton("عرض التفاصيل - View Details")
        self.view_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.view_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 2px solid rgba(255, 255, 255, 0.5);
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.3);
                border-color: white;
            }
        """)
        self.view_btn.clicked.connect(self.view_details_clicked.emit)
        layout.addWidget(self.view_btn)
        
        # زر الإغلاق
        close_btn = QPushButton("✕")
        close_btn.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: none;
                border-radius: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.4);
            }
        """)
        close_btn.clicked.connect(self.hide)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def update_alert(self, low_stock_items):
        """تحديث التنبيه بناءً على المواد منخفضة المخزون"""
        self.low_stock_count = len(low_stock_items)
        
        if self.low_stock_count > 0:
            if self.low_stock_count == 1:
                text = f"🚨 تحذير: مادة واحدة نفد مخزونها - Warning: 1 item is low on stock"
            else:
                text = f"🚨 تحذير: {self.low_stock_count} مواد نفد مخزونها - Warning: {self.low_stock_count} items are low on stock"
            
            self.alert_text.setText(text)
            self.show()
            
            # تأثير وميض
            self.start_blink_effect()
        else:
            self.hide()
    
    def start_blink_effect(self):
        """تأثير وميض للفت الانتباه"""
        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.toggle_opacity)
        self.blink_timer.start(1000)  # كل ثانية
        
        # إيقاف الوميض بعد 10 ثوان
        QTimer.singleShot(10000, self.stop_blink_effect)
    
    def toggle_opacity(self):
        """تبديل الشفافية للوميض"""
        current_style = self.styleSheet()
        if "opacity: 0.7" in current_style:
            new_style = current_style.replace("opacity: 0.7;", "")
        else:
            new_style = current_style.replace("background:", "opacity: 0.7; background:")
        self.setStyleSheet(new_style)
    
    def stop_blink_effect(self):
        """إيقاف تأثير الوميض"""
        if hasattr(self, 'blink_timer'):
            self.blink_timer.stop()
        # إعادة الشفافية الطبيعية
        current_style = self.styleSheet()
        new_style = current_style.replace("opacity: 0.7;", "")
        self.setStyleSheet(new_style)