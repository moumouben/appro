import os
import shutil
import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path
from PyPDF2 import PdfMerger
from src.services.ocr_service import OCRService


class ArchivingService:
    def __init__(self, db, archive_root=None):
        self.db = db
        if archive_root is None:
            # Use AppData folder for archives
            appdata = os.getenv('APPDATA')
            if appdata:
                app_data_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT'
            else:
                app_data_dir = Path.home() / '.ETUSAT_APPROVISIONNEMENT'
            app_data_dir.mkdir(parents=True, exist_ok=True)
            self.archive_root = app_data_dir / "archives"
        else:
            self.archive_root = Path(archive_root)
        
        self.archive_root.mkdir(exist_ok=True)
        self.ocr_service = OCRService()
        self._init_archive_structure()

    def _init_archive_structure(self):
        """إنشاء هيكل الأرشيف الأساسي"""
        subdirs = ['invoices', 'purchase_orders', 'contracts', 'receipts', 'other']
        for subdir in subdirs:
            (self.archive_root / subdir).mkdir(exist_ok=True)

    def archive_document(self, source_path, doc_type, supplier_name=None, related_id=None, 
                        keywords=None, scanned_by=None, user_id=None):
        """أرشفة وثيقة مع OCR والفهرسة"""
        try:
            source_file = Path(source_path)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{doc_type}"
            
            if supplier_name:
                clean_supplier = "".join(c for c in supplier_name if c.isalnum() or c in '-_')
                filename += f"_{clean_supplier}"
            
            filename += source_file.suffix.lower()
            
            doc_category = self._get_category(doc_type)
            archive_path = self.archive_root / doc_category / filename
            
            shutil.copy2(source_path, archive_path)
            
            file_hash = self._calculate_hash(archive_path)
            
            ocr_text = ""
            if source_file.suffix.lower() in ['.pdf', '.jpg', '.jpeg', '.png', '.tiff']:
                ocr_text = self.ocr_service.extract_text_from_image(str(archive_path))
            
            extracted_data = self.ocr_service.extract_invoice_data(ocr_text)
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO documents (
                    reference, related_type, related_id, file_name, storage_path,
                    mime_type, file_size, ocr_text, scanned_by, keywords, checksum, secure
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                extracted_data.get('invoice_number') or f"{doc_type}_{timestamp}",
                doc_type,
                related_id,
                filename,
                str(archive_path),
                source_file.suffix,
                source_file.stat().st_size,
                ocr_text,
                scanned_by or user_id,
                keywords or ";".join([
                    extracted_data.get('invoice_number', ''),
                    supplier_name or '',
                    doc_type
                ]),
                file_hash,
                1
            ))
            
            conn.commit()
            doc_id = cursor.lastrowid
            conn.close()
            
            return {
                'success': True,
                'doc_id': doc_id,
                'archive_path': str(archive_path),
                'extracted_data': extracted_data,
                'message': 'تم أرشفة المستند بنجاح'
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'خطأ أثناء أرشفة المستند: {str(e)}'
            }

    def search_documents(self, query, search_type='all'):
        """البحث في المستندات المؤرشفة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if search_type == 'full_text':
                cursor.execute('''
                    SELECT * FROM documents 
                    WHERE (ocr_text LIKE ? OR keywords LIKE ? OR reference LIKE ?)
                    AND deleted = 0
                    ORDER BY scan_date DESC
                ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
            else:
                cursor.execute('''
                    SELECT * FROM documents 
                    WHERE (reference LIKE ? OR keywords LIKE ? OR file_name LIKE ?)
                    AND deleted = 0
                    ORDER BY scan_date DESC
                ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
            
            results = cursor.fetchall()
            conn.close()
            
            return list(results) if results else []
        
        except Exception as e:
            return []

    def link_document_to_record(self, doc_id, related_type, related_id):
        """ربط وثيقة بسجل موجود"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE documents 
                SET related_type = ?, related_id = ?
                WHERE id = ?
            ''', (related_type, related_id, doc_id))
            
            conn.commit()
            conn.close()
            
            return True, 'تم ربط المستند بنجاح'
        
        except Exception as e:
            return False, str(e)

    def get_document_by_id(self, doc_id):
        """الحصول على تفاصيل وثيقة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM documents WHERE id = ? AND deleted = 0
            ''', (doc_id,))
            
            doc = cursor.fetchone()
            conn.close()
            
            return dict(doc) if doc else None
        
        except Exception:
            return None

    def delete_document_secure(self, doc_id, permanent=False):
        """حذف آمن للوثيقة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if permanent:
                cursor.execute('SELECT storage_path FROM documents WHERE id = ?', (doc_id,))
                doc = cursor.fetchone()
                
                if doc and os.path.exists(doc['storage_path']):
                    os.remove(doc['storage_path'])
                
                cursor.execute('DELETE FROM documents WHERE id = ?', (doc_id,))
            else:
                cursor.execute('''
                    UPDATE documents 
                    SET deleted = 1
                    WHERE id = ?
                ''', (doc_id,))
            
            conn.commit()
            conn.close()
            
            return True, 'تم حذف المستند بنجاح'
        
        except Exception as e:
            return False, str(e)

    def _calculate_hash(self, file_path):
        """حساب checksum للملف"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def _get_category(self, doc_type):
        """تحديد فئة الوثيقة"""
        categories = {
            'invoice': 'invoices',
            'purchase_order': 'purchase_orders',
            'contract': 'contracts',
            'receipt': 'receipts'
        }
        return categories.get(doc_type, 'other')

    def get_document_statistics(self):
        """إحصائيات الأرشيف"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    related_type,
                    COUNT(*) as count,
                    SUM(file_size) as total_size
                FROM documents
                WHERE deleted = 0
                GROUP BY related_type
            ''')
            
            stats = cursor.fetchall()
            conn.close()
            
            return list(stats) if stats else []
        
        except Exception:
            return []

    def setup_retention_policy(self, doc_type, days_to_retain):
        """إعداد سياسة الاحتفاظ بالملفات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS retention_policies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_type TEXT NOT NULL UNIQUE,
                    days_to_retain INTEGER NOT NULL,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                INSERT OR REPLACE INTO retention_policies (doc_type, days_to_retain)
                VALUES (?, ?)
            ''', (doc_type, days_to_retain))
            
            conn.commit()
            conn.close()
            
            return True, 'تم تعيين سياسة الاحتفاظ بنجاح'
        
        except Exception as e:
            return False, str(e)

    def apply_retention_policies(self):
        """تطبيق سياسات الاحتفاظ والحذف الآمن"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT d.id, p.days_to_retain
                FROM documents d
                LEFT JOIN retention_policies p ON d.related_type = p.doc_type
                WHERE d.deleted = 0
                AND p.days_to_retain IS NOT NULL
                AND datetime(d.scan_date, '+' || p.days_to_retain || ' days') < datetime('now')
            ''')
            
            expired_docs = cursor.fetchall()
            deleted_count = 0
            
            for doc in expired_docs:
                success, _ = self.delete_document_secure(doc['id'], permanent=True)
                if success:
                    deleted_count += 1
            
            conn.close()
            
            return True, f'تم حذف {deleted_count} مستند منتهي الصلاحية'
        
        except Exception as e:
            return False, str(e)
