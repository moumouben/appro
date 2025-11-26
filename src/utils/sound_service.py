import sys
import threading
from PyQt6.QtCore import QObject, pyqtSignal

class SoundService(QObject):
    def __init__(self):
        super().__init__()
        self.enabled = True
    
    def play_notification(self):
        """تشغيل صوت التنبيه"""
        if not self.enabled:
            return
        
        try:
            if sys.platform == "win32":
                import winsound
                # تشغيل صوت النظام
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            else:
                # للأنظمة الأخرى
                print('\a')  # Bell sound
        except Exception as e:
            print(f"Sound error: {e}")
    
    def play_success(self):
        """تشغيل صوت النجاح"""
        if not self.enabled:
            return
        
        try:
            if sys.platform == "win32":
                import winsound
                winsound.MessageBeep(winsound.MB_OK)
            else:
                print('\a')
        except Exception as e:
            print(f"Sound error: {e}")
    
    def play_warning(self):
        """تشغيل صوت التحذير"""
        if not self.enabled:
            return
        
        try:
            if sys.platform == "win32":
                import winsound
                winsound.MessageBeep(winsound.MB_ICONHAND)
            else:
                print('\a')
        except Exception as e:
            print(f"Sound error: {e}")
    
    def play_low_stock_alert(self):
        """تشغيل تنبيه المخزون المنخفض"""
        if not self.enabled:
            return
        
        def play_sequence():
            try:
                if sys.platform == "win32":
                    import winsound
                    import time
                    # تشغيل 3 أصوات متتالية
                    for _ in range(3):
                        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                        time.sleep(0.3)
                else:
                    for _ in range(3):
                        print('\a')
            except Exception as e:
                print(f"Sound error: {e}")
        
        # تشغيل في thread منفصل لعدم تجميد الواجهة
        thread = threading.Thread(target=play_sequence)
        thread.daemon = True
        thread.start()
    
    def set_enabled(self, enabled):
        """تفعيل/إلغاء تفعيل الأصوات"""
        self.enabled = enabled
    
    def is_enabled(self):
        """التحقق من حالة تفعيل الأصوات"""
        return self.enabled