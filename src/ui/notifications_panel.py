from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
    QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from src.utils.notifications import AlertLevel

class NotificationPanel(QWidget):
    def __init__(self, notification_manager):
        super().__init__()
        self.notification_manager = notification_manager
        self.setWindowTitle("🔔 Notifications")
        self.setGeometry(100, 100, 600, 500)
        self.setStyleSheet("""
            QWidget {
                background-color: #f9fafb;
            }
        """)
        
        self.init_ui()
        
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_alerts)
        self.refresh_timer.start(5000)
    
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        header_layout = QHBoxLayout()
        
        title = QLabel("🔔 Notifications")
        title.setFont(QFont('Segoe UI', 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #6366f1;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        unread_count = self.notification_manager.get_unread_count()
        self.unread_label = QLabel(f"{unread_count} unread")
        self.unread_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        self.unread_label.setStyleSheet("color: #ef4444;")
        header_layout.addWidget(self.unread_label)
        
        main_layout.addLayout(header_layout)
        
        buttons_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setMinimumHeight(40)
        refresh_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #6366f1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4f46e5;
            }
        """)
        refresh_btn.clicked.connect(self.refresh_alerts)
        buttons_layout.addWidget(refresh_btn)
        
        mark_read_btn = QPushButton("✓ Mark All as Read")
        mark_read_btn.setMinimumHeight(40)
        mark_read_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        mark_read_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        mark_read_btn.clicked.connect(self.mark_all_read)
        buttons_layout.addWidget(mark_read_btn)
        
        clear_btn = QPushButton("🗑️ Clear All")
        clear_btn.setMinimumHeight(40)
        clear_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dc2626;
            }
        """)
        clear_btn.clicked.connect(self.clear_alerts)
        buttons_layout.addWidget(clear_btn)
        
        main_layout.addLayout(buttons_layout)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                background-color: white;
            }
        """)
        
        self.alerts_container = QWidget()
        self.alerts_layout = QVBoxLayout(self.alerts_container)
        self.alerts_layout.setContentsMargins(0, 0, 0, 0)
        self.alerts_layout.setSpacing(10)
        
        scroll.setWidget(self.alerts_container)
        main_layout.addWidget(scroll)
        
        self.setLayout(main_layout)
        self.refresh_alerts()
    
    def refresh_alerts(self):
        self.notification_manager.check_all_alerts()
        
        while self.alerts_layout.count():
            child = self.alerts_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        alerts = self.notification_manager.alerts
        
        if not alerts:
            no_alerts_label = QLabel("✅ No notifications")
            no_alerts_label.setFont(QFont('Segoe UI', 12))
            no_alerts_label.setStyleSheet("color: #10b981; padding: 20px;")
            no_alerts_label.setAlignment(Qt.AlignCenter)
            self.alerts_layout.addWidget(no_alerts_label)
        else:
            for alert in alerts:
                self.alerts_layout.addWidget(self.create_alert_widget(alert))
        
        self.alerts_layout.addStretch()
        
        unread_count = self.notification_manager.get_unread_count()
        self.unread_label.setText(f"{unread_count} unread")
        
        critical_count = len(self.notification_manager.get_critical_alerts())
        if critical_count > 0:
            self.unread_label.setStyleSheet(f"color: #ef4444; font-weight: bold;")
    
    def create_alert_widget(self, alert):
        widget = QFrame()
        widget.setStyleSheet(f"""
            QFrame {{
                border-left: 4px solid;
                border-radius: 4px;
                background-color: white;
                padding: 12px;
            }}
        """)
        
        if alert.level == AlertLevel.CRITICAL:
            widget.setStyleSheet(f"""
                QFrame {{
                    border-left: 4px solid #ef4444;
                    border-radius: 4px;
                    background-color: #fef2f2;
                    padding: 12px;
                }}
            """)
            title_color = "#dc2626"
        elif alert.level == AlertLevel.WARNING:
            widget.setStyleSheet(f"""
                QFrame {{
                    border-left: 4px solid #f59e0b;
                    border-radius: 4px;
                    background-color: #fffbeb;
                    padding: 12px;
                }}
            """)
            title_color = "#d97706"
        else:
            widget.setStyleSheet(f"""
                QFrame {{
                    border-left: 4px solid #3b82f6;
                    border-radius: 4px;
                    background-color: #eff6ff;
                    padding: 12px;
                }}
            """)
            title_color = "#1d4ed8"
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        title_label = QLabel(alert.title)
        title_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {title_color};")
        title_label.setWordWrap(True)
        layout.addWidget(title_label)
        
        message_label = QLabel(alert.message)
        message_label.setFont(QFont('Segoe UI', 10))
        message_label.setStyleSheet("color: #6b7280;")
        message_label.setWordWrap(True)
        layout.addWidget(message_label)
        
        time_label = QLabel(alert.timestamp.strftime('%H:%M:%S'))
        time_label.setFont(QFont('Segoe UI', 9))
        time_label.setStyleSheet("color: #9ca3af;")
        layout.addWidget(time_label)
        
        return widget
    
    def mark_all_read(self):
        self.notification_manager.mark_all_as_read()
        self.refresh_alerts()
    
    def clear_alerts(self):
        reply = QMessageBox.question(self, 'Clear All Alerts',
            'Are you sure you want to clear all notifications?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.notification_manager.clear_alerts()
            self.refresh_alerts()
    
    def closeEvent(self, event):
        self.refresh_timer.stop()
        event.accept()
