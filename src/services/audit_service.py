import json
from datetime import datetime, timedelta


class AuditService:
    def __init__(self, db):
        self.db = db

    def log_action(self, user_id, username, action, module, entity_type, entity_id,
                  entity_name, operation, old_values=None, new_values=None, 
                  status='Success', notes='', ip_address=''):
        """تسجيل عملية في دفتر الحسابات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            old_vals_str = json.dumps(old_values) if old_values else ''
            new_vals_str = json.dumps(new_values) if new_values else ''
            
            cursor.execute('''
                INSERT INTO audit_logs 
                (user_id, username, action, module, entity_type, entity_id, 
                 entity_name, operation, old_values, new_values, status, 
                 ip_address, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, username, action, module, entity_type, entity_id,
                  entity_name, operation, old_vals_str, new_vals_str, status,
                  ip_address, notes))
            
            audit_id = cursor.lastrowid
            
            if old_values and new_values:
                for key in new_values:
                    old_val = old_values.get(key, '')
                    new_val = new_values.get(key, '')
                    
                    if old_val != new_val:
                        cursor.execute('''
                            INSERT INTO audit_changes (audit_log_id, field_name, old_value, new_value)
                            VALUES (?, ?, ?, ?)
                        ''', (audit_id, key, str(old_val), str(new_val)))
            
            conn.commit()
            conn.close()
            
            return True, audit_id, 'تم تسجيل العملية بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def log_create(self, user_id, username, module, entity_type, entity_id, 
                  entity_name, new_values, notes=''):
        """تسجيل عملية إنشاء"""
        return self.log_action(user_id, username, 'CREATE', module, entity_type, 
                             entity_id, entity_name, 'CREATE', {}, new_values, 
                             'Success', notes)

    def log_update(self, user_id, username, module, entity_type, entity_id,
                  entity_name, old_values, new_values, notes=''):
        """تسجيل عملية تحديث"""
        return self.log_action(user_id, username, 'UPDATE', module, entity_type,
                             entity_id, entity_name, 'UPDATE', old_values, 
                             new_values, 'Success', notes)

    def log_delete(self, user_id, username, module, entity_type, entity_id,
                  entity_name, deleted_values, notes=''):
        """تسجيل عملية حذف"""
        return self.log_action(user_id, username, 'DELETE', module, entity_type,
                             entity_id, entity_name, 'DELETE', deleted_values, {}, 
                             'Success', notes)

    def log_approval(self, user_id, username, module, entity_type, entity_id,
                    entity_name, approval_status, notes=''):
        """تسجيل عملية موافقة"""
        return self.log_action(user_id, username, 'APPROVAL', module, entity_type,
                             entity_id, entity_name, 'APPROVE', {}, 
                             {'status': approval_status}, 'Success', notes)

    def get_audit_logs(self, filters=None, limit=1000, offset=0):
        """الحصول على سجلات التدقيق"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = 'SELECT * FROM audit_logs WHERE 1=1'
            params = []
            
            if filters:
                if filters.get('user_id'):
                    query += ' AND user_id = ?'
                    params.append(filters['user_id'])
                
                if filters.get('module'):
                    query += ' AND module = ?'
                    params.append(filters['module'])
                
                if filters.get('action'):
                    query += ' AND action = ?'
                    params.append(filters['action'])
                
                if filters.get('entity_type'):
                    query += ' AND entity_type = ?'
                    params.append(filters['entity_type'])
                
                if filters.get('date_start'):
                    query += ' AND DATE(timestamp) >= ?'
                    params.append(filters['date_start'])
                
                if filters.get('date_end'):
                    query += ' AND DATE(timestamp) <= ?'
                    params.append(filters['date_end'])
                
                if filters.get('status'):
                    query += ' AND status = ?'
                    params.append(filters['status'])
            
            query += ' ORDER BY timestamp DESC LIMIT ? OFFSET ?'
            params.extend([limit, offset])
            
            cursor.execute(query, params)
            logs = cursor.fetchall()
            conn.close()
            
            return list(logs) if logs else []
        
        except Exception:
            return []

    def get_entity_history(self, entity_type, entity_id):
        """الحصول على سجل التغييرات لكيان معين"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT a.*, u.full_name
                FROM audit_logs a
                LEFT JOIN users u ON a.user_id = u.id
                WHERE a.entity_type = ? AND a.entity_id = ?
                ORDER BY a.timestamp DESC
            ''', (entity_type, entity_id))
            
            history = cursor.fetchall()
            conn.close()
            
            return list(history) if history else []
        
        except Exception:
            return []

    def get_user_activity(self, user_id, days=30):
        """الحصول على نشاط المستخدم"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM audit_logs
                WHERE user_id = ? 
                AND timestamp >= datetime('now', '-' || ? || ' days')
                ORDER BY timestamp DESC
            ''', (user_id, days))
            
            activity = cursor.fetchall()
            conn.close()
            
            return list(activity) if activity else []
        
        except Exception:
            return []

    def get_activity_summary(self, days=7):
        """ملخص النشاط"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    DATE(timestamp) as date,
                    action,
                    COUNT(*) as count,
                    module,
                    status
                FROM audit_logs
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                GROUP BY DATE(timestamp), action, module, status
                ORDER BY date DESC
            ''', (days,))
            
            summary = cursor.fetchall()
            conn.close()
            
            return list(summary) if summary else []
        
        except Exception:
            return []

    def get_module_statistics(self):
        """إحصائيات العمليات حسب الوحدة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    module,
                    action,
                    COUNT(*) as count,
                    status
                FROM audit_logs
                GROUP BY module, action, status
                ORDER BY count DESC
            ''')
            
            stats = cursor.fetchall()
            conn.close()
            
            return list(stats) if stats else []
        
        except Exception:
            return []

    def get_high_risk_activities(self, days=7):
        """الحصول على العمليات عالية الخطورة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            high_risk_actions = ['DELETE', 'APPROVAL_REJECT', 'MODIFY_PERMISSION']
            
            placeholders = ','.join('?' * len(high_risk_actions))
            query = f'''
                SELECT a.*, u.full_name
                FROM audit_logs a
                LEFT JOIN users u ON a.user_id = u.id
                WHERE a.action IN ({placeholders})
                AND a.timestamp >= datetime('now', '-' || ? || ' days')
                ORDER BY a.timestamp DESC
            '''
            
            params = high_risk_actions + [days]
            
            cursor.execute(query, params)
            activities = cursor.fetchall()
            conn.close()
            
            return list(activities) if activities else []
        
        except Exception:
            return []

    def export_audit_logs(self, filters=None):
        """تصدير سجلات التدقيق"""
        try:
            logs = self.get_audit_logs(filters, limit=10000)
            
            export_data = []
            for log in logs:
                log_dict = dict(log)
                log_dict['timestamp'] = log['timestamp']
                log_dict['old_values'] = json.loads(log['old_values']) if log['old_values'] else {}
                log_dict['new_values'] = json.loads(log['new_values']) if log['new_values'] else {}
                export_data.append(log_dict)
            
            return export_data
        
        except Exception:
            return []

    def cleanup_old_logs(self, days_to_keep=365):
        """تنظيف السجلات القديمة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cutoff_date = (datetime.now() - timedelta(days=days_to_keep)).strftime('%Y-%m-%d')
            
            cursor.execute('''
                DELETE FROM audit_changes 
                WHERE audit_log_id IN (
                    SELECT id FROM audit_logs WHERE DATE(timestamp) < ?
                )
            ''', (cutoff_date,))
            
            cursor.execute('''
                DELETE FROM audit_logs WHERE DATE(timestamp) < ?
            ''', (cutoff_date,))
            
            conn.commit()
            deleted_count = cursor.rowcount
            conn.close()
            
            return True, f'تم حذف {deleted_count} سجل قديم'
        
        except Exception as e:
            return False, str(e)

    def get_changes_for_log(self, audit_log_id):
        """الحصول على التفاصيل التفصيلية للتغييرات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM audit_changes WHERE audit_log_id = ?
            ''', (audit_log_id,))
            
            changes = cursor.fetchall()
            conn.close()
            
            return list(changes) if changes else []
        
        except Exception:
            return []
