from datetime import datetime
from src.services.email_service import EmailService


class AdvancedNotificationService:
    def __init__(self, db, email_config=None):
        self.db = db
        self.email_service = EmailService(
            sender_email=email_config.get('sender_email', '') if email_config else '',
            sender_password=email_config.get('sender_password', '') if email_config else ''
        ) if email_config else None

    def create_notification(self, user_id, title, message, notification_type, 
                           related_entity_type, related_entity_id, priority='Normal'):
        """إنشاء إشعار"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO notifications 
                (user_id, title, message, notification_type, related_entity_type, 
                 related_entity_id, priority, read_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, title, message, notification_type, related_entity_type,
                  related_entity_id, priority, 0))
            
            conn.commit()
            notif_id = cursor.lastrowid
            conn.close()
            
            return True, notif_id, 'تم إنشاء الإشعار بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def send_approval_notification(self, approver_id, approver_email, 
                                   doc_type, doc_number, doc_amount, created_by):
        """إرسال إشعار الموافقة"""
        try:
            title = f"طلب موافقة جديد: {doc_type}"
            message = f"طلب موافقة على {doc_type} #{doc_number} بمبلغ {doc_amount:.2f} دج"
            
            self.create_notification(approver_id, title, message, 'APPROVAL', 
                                   doc_type, None, 'High')
            
            if self.email_service:
                self.email_service.send_approval_notification(
                    approver_email, doc_type, doc_number, doc_amount
                )
            
            return True, 'تم إرسال إشعار الموافقة'
        
        except Exception as e:
            return False, str(e)

    def send_low_stock_alerts(self, articles):
        """إرسال تنبيهات المخزون المنخفض"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, email FROM users WHERE role IN ('admin', 'warehouse')")
            managers = cursor.fetchall()
            conn.close()
            
            for article in articles:
                title = f"تنبيه: مادة برقم المخزون منخفض - {article['nom']}"
                message = f"المخزون الحالي: {article['stock_actuel']}, الحد الأدنى: {article['stock_min']}"
                
                for manager in managers:
                    self.create_notification(
                        manager['id'], title, message, 'STOCK_ALERT',
                        'Article', article['id'], 'High'
                    )
                    
                    if self.email_service and manager['email']:
                        self.email_service.send_low_stock_alert(manager['email'], [article])
            
            return True, f'تم إرسال {len(articles)} تنبيه مخزون'
        
        except Exception as e:
            return False, str(e)

    def send_delivery_notifications(self, grn_id, supplier_name, items_count):
        """إرسال إشعارات الاستقبال"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, email FROM users WHERE role IN ('admin', 'finance')")
            recipients = cursor.fetchall()
            conn.close()
            
            title = f"تم استقبال بضائع من {supplier_name}"
            message = f"تم استقبال {items_count} مادة من المورد {supplier_name}"
            
            for recipient in recipients:
                self.create_notification(
                    recipient['id'], title, message, 'DELIVERY',
                    'GRN', grn_id, 'Normal'
                )
                
                if self.email_service and recipient['email']:
                    self.email_service.send_delivery_notification(
                        recipient['email'], f"GRN-{grn_id}", supplier_name, items_count
                    )
            
            return True, 'تم إرسال إشعارات الاستقبال'
        
        except Exception as e:
            return False, str(e)

    def send_invoice_notifications(self, invoice_id, invoice_number, amount, due_date):
        """إرسال إشعارات الفاتورة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, email FROM users WHERE role IN ('admin', 'finance')")
            recipients = cursor.fetchall()
            conn.close()
            
            title = f"فاتورة جديدة: {invoice_number}"
            message = f"فاتورة جديدة بقيمة {amount:.2f} دج، مستحقة في {due_date}"
            
            for recipient in recipients:
                self.create_notification(
                    recipient['id'], title, message, 'INVOICE',
                    'Invoice', invoice_id, 'Normal'
                )
                
                if self.email_service and recipient['email']:
                    self.email_service.send_invoice_alert(
                        recipient['email'], invoice_number, amount, due_date
                    )
            
            return True, 'تم إرسال إشعارات الفاتورة'
        
        except Exception as e:
            return False, str(e)

    def send_overdue_invoice_alerts(self, overdue_invoices):
        """إرسال تنبيهات الفواتير المتأخرة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, email FROM users WHERE role = 'admin'")
            admins = cursor.fetchall()
            conn.close()
            
            for invoice in overdue_invoices:
                days_overdue = invoice.get('days_overdue', 0)
                
                title = f"تنبيه: فاتورة متأخرة - {invoice['numero_facture']}"
                message = f"الفاتورة متأخرة بمدة {days_overdue} أيام، المبلغ: {invoice['montant_total']:.2f} دج"
                
                for admin in admins:
                    self.create_notification(
                        admin['id'], title, message, 'OVERDUE_INVOICE',
                        'Invoice', invoice['id'], 'High'
                    )
                    
                    if self.email_service and admin['email']:
                        self.email_service.send_overdue_alert(
                            admin['email'], invoice['numero_facture'],
                            invoice['montant_total'], days_overdue
                        )
            
            return True, f'تم إرسال {len(overdue_invoices)} تنبيه فواتير متأخرة'
        
        except Exception as e:
            return False, str(e)

    def send_maintenance_reminders(self, due_maintenance):
        """إرسال تذكيرات الصيانة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, email FROM users WHERE role IN ('admin', 'maintenance')")
            technicians = cursor.fetchall()
            conn.close()
            
            for maintenance in due_maintenance:
                title = f"تذكير: صيانة مستحقة - {maintenance['equip_nom']}"
                message = f"معدة: {maintenance['equip_nom']}, موعد الصيانة: {maintenance['prochaine_maintenance']}"
                
                for tech in technicians:
                    self.create_notification(
                        tech['id'], title, message, 'MAINTENANCE_DUE',
                        'Equipment', maintenance['equipement_id'], 'High'
                    )
                    
                    if self.email_service and tech['email']:
                        self.email_service.send_maintenance_reminder(
                            tech['email'], maintenance['equip_nom'],
                            maintenance['prochaine_maintenance']
                        )
            
            return True, f'تم إرسال {len(due_maintenance)} تذكير صيانة'
        
        except Exception as e:
            return False, str(e)

    def mark_as_read(self, notification_id):
        """تحديث الإشعار كمقروء"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE notifications SET read_status = 1 WHERE id = ?', 
                         (notification_id,))
            
            conn.commit()
            conn.close()
            
            return True, 'تم تحديث الإشعار'
        
        except Exception as e:
            return False, str(e)

    def get_user_notifications(self, user_id, unread_only=False):
        """الحصول على إشعارات المستخدم"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = 'SELECT * FROM notifications WHERE user_id = ?'
            params = [user_id]
            
            if unread_only:
                query += ' AND read_status = 0'
            
            query += ' ORDER BY created_at DESC LIMIT 100'
            
            cursor.execute(query, params)
            notifications = cursor.fetchall()
            conn.close()
            
            return list(notifications) if notifications else []
        
        except Exception:
            return []

    def get_notification_summary(self, user_id):
        """ملخص الإشعارات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    notification_type,
                    COUNT(*) as count,
                    SUM(CASE WHEN read_status = 0 THEN 1 ELSE 0 END) as unread
                FROM notifications
                WHERE user_id = ?
                GROUP BY notification_type
            ''', (user_id,))
            
            summary = cursor.fetchall()
            conn.close()
            
            return list(summary) if summary else []
        
        except Exception:
            return []

    def create_notification_rule(self, user_id, notification_type, send_email=True, 
                                 send_in_app=True):
        """إنشاء قاعدة إشعارات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO notification_rules 
                (user_id, notification_type, send_email, send_in_app)
                VALUES (?, ?, ?, ?)
            ''', (user_id, notification_type, send_email, send_in_app))
            
            conn.commit()
            conn.close()
            
            return True, 'تم حفظ قاعدة الإشعارات'
        
        except Exception as e:
            return False, str(e)

    def get_notification_preferences(self, user_id):
        """الحصول على تفضيلات الإشعارات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM notification_rules WHERE user_id = ?
            ''', (user_id,))
            
            preferences = cursor.fetchall()
            conn.close()
            
            return list(preferences) if preferences else []
        
        except Exception:
            return []
