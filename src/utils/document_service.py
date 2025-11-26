import hashlib
import mimetypes
import os
from datetime import datetime
from pathlib import Path


class DocumentService:
    def __init__(self, db, storage_dir=None):
        self.db = db
        self.storage_dir = Path(storage_dir or "documents_storage")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save_document_from_bytes(self, file_name, data, reference=None, related_type=None, related_id=None, keywords=None, secure=False, scanned_by=None, mime_type=None, ocr_text=None):
        storage_path = None
        try:
            storage_path = self._generate_storage_path(file_name)
            with open(storage_path, "wb") as target:
                target.write(data)
            detected_mime = mime_type or mimetypes.guess_type(file_name)[0] or "application/octet-stream"
            file_size = storage_path.stat().st_size
            checksum = self._calculate_checksum(data)
            document_id = self.db.add_document(reference, related_type, related_id, file_name, str(storage_path), detected_mime, file_size, ocr_text, scanned_by, keywords, checksum, 1 if secure else 0)
            if document_id is None:
                storage_path.unlink(missing_ok=True)
                return False, "database_error"
            return True, document_id
        except Exception as error:
            if storage_path and storage_path.exists():
                try:
                    storage_path.unlink()
                except Exception:
                    pass
            return False, str(error)

    def save_document_from_path(self, source_path, reference=None, related_type=None, related_id=None, keywords=None, secure=False, scanned_by=None, mime_type=None, ocr_text=None):
        path = Path(source_path)
        if not path.exists() or not path.is_file():
            return False, "invalid_source"
        data = path.read_bytes()
        detected_mime = mime_type or mimetypes.guess_type(path.name)[0]
        return self.save_document_from_bytes(path.name, data, reference, related_type, related_id, keywords, secure, scanned_by, detected_mime, ocr_text)

    def fetch_documents(self, related_type=None, related_id=None, include_deleted=False):
        return self.db.get_documents(related_type, related_id, include_deleted)

    def fetch_document(self, document_id):
        return self.db.get_document(document_id)

    def update_document(self, document_id, reference=None, keywords=None, secure=False):
        return self.db.update_document_metadata(document_id, reference, keywords, 1 if secure else 0)

    def soft_delete_document(self, document_id):
        metadata = self.db.get_document(document_id)
        if not metadata:
            return False
        result = self.db.soft_delete_document(document_id)
        return result

    def read_document_bytes(self, document_id):
        metadata = self.db.get_document(document_id)
        if not metadata or metadata['deleted']:
            return None
        path = Path(metadata['storage_path'])
        if not path.exists():
            return None
        try:
            return path.read_bytes()
        except Exception:
            return None

    def _generate_storage_path(self, file_name):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = self._sanitize_name(file_name)
        return self.storage_dir / f"{timestamp}_{safe_name}"

    def _sanitize_name(self, file_name):
        keep_chars = "-_.() "
        sanitized = ''.join(c for c in file_name if c.isalnum() or c in keep_chars)
        return sanitized or datetime.now().strftime("document_%Y%m%d")

    def _calculate_checksum(self, data):
        return hashlib.sha256(data).hexdigest()
