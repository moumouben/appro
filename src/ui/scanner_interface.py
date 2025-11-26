from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QFileDialog, QMessageBox, QProgressBar, QTextEdit, QTableWidget,
    QTableWidgetItem, QGroupBox, QSpinBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QFont, QPixmap
from pathlib import Path
import threading
from src.services.archiving_service import ArchivingService
from src.utils.localization import translator


class ScannerThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(dict)

    def __init__(self, archiving_service, files, doc_type, supplier_name, keywords, user_id):
        super().__init__()
        self.archiving_service = archiving_service
        self.files = files
        self.doc_type = doc_type
        self.supplier_name = supplier_name
        self.keywords = keywords
        self.user_id = user_id

    def run(self):
        results = []
        for idx, file_path in enumerate(self.files):
            result = self.archiving_service.archive_document(
                file_path,
                self.doc_type,
                self.supplier_name,
                keywords=self.keywords,
                user_id=self.user_id
            )
            results.append(result)
            self.progress.emit(int((idx + 1) / len(self.files) * 100))
        
        self.finished.emit({'results': results, 'total': len(results)})


class ScannerWidget(QWidget):
    def __init__(self, db, current_user):
        super().__init__()
        self.db = db
        self.current_user = current_user
        self.archiving_service = ArchivingService(db)
        self.selected_files = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("ماسح الوثائق الضوئي - Document Scanner")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        form_layout = QHBoxLayout()
        
        doc_type_label = QLabel("نوع الوثيقة / Document Type:")
        self.doc_type_combo = QComboBox()
        self.doc_type_combo.addItems([
            "invoice",
            "purchase_order",
            "contract",
            "receipt",
            "other"
        ])
        form_layout.addWidget(doc_type_label)
        form_layout.addWidget(self.doc_type_combo)
        
        supplier_label = QLabel("المورد / Supplier:")
        self.supplier_input = QLineEdit()
        form_layout.addWidget(supplier_label)
        form_layout.addWidget(self.supplier_input)
        
        layout.addLayout(form_layout)
        
        files_group = QGroupBox("الملفات المحددة / Selected Files")
        files_layout = QVBoxLayout()
        
        self.files_table = QTableWidget()
        self.files_table.setColumnCount(3)
        self.files_table.setHorizontalHeaderLabels(["اسم الملف / File Name", "الحجم / Size", "الإجراء / Action"])
        files_layout.addWidget(self.files_table)
        
        files_button_layout = QHBoxLayout()
        
        select_files_btn = QPushButton("اختيار الملفات / Select Files")
        select_files_btn.clicked.connect(self.select_files)
        files_button_layout.addWidget(select_files_btn)
        
        clear_btn = QPushButton("مسح / Clear")
        clear_btn.clicked.connect(self.clear_files)
        files_button_layout.addWidget(clear_btn)
        
        files_layout.addLayout(files_button_layout)
        files_group.setLayout(files_layout)
        layout.addWidget(files_group)
        
        keywords_label = QLabel("الكلمات المفتاحية / Keywords (فاصل بفواصل):")
        self.keywords_input = QLineEdit()
        layout.addWidget(keywords_label)
        layout.addWidget(self.keywords_input)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        ocr_group = QGroupBox("معاينة النص المستخرج / OCR Preview")
        ocr_layout = QVBoxLayout()
        self.ocr_text = QTextEdit()
        self.ocr_text.setReadOnly(True)
        ocr_layout.addWidget(self.ocr_text)
        ocr_group.setLayout(ocr_layout)
        layout.addWidget(ocr_group)
        
        button_layout = QHBoxLayout()
        
        scan_btn = QPushButton("مسح ضوئي / Scan & Archive")
        scan_btn.clicked.connect(self.start_scanning)
        button_layout.addWidget(scan_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)

    def select_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "اختيار الملفات / Select Files",
            "",
            "Image Files (*.jpg *.jpeg *.png *.tiff);;PDF Files (*.pdf);;All Files (*)"
        )
        
        if files:
            self.selected_files = files
            self.update_files_table()

    def update_files_table(self):
        self.files_table.setRowCount(0)
        
        for file_path in self.selected_files:
            path = Path(file_path)
            row = self.files_table.rowCount()
            self.files_table.insertRow(row)
            
            file_name = QTableWidgetItem(path.name)
            size_kb = path.stat().st_size / 1024
            size_item = QTableWidgetItem(f"{size_kb:.2f} KB")
            
            remove_btn = QPushButton("حذف / Remove")
            remove_btn.clicked.connect(lambda checked, r=row: self.remove_file(r))
            
            self.files_table.setItem(row, 0, file_name)
            self.files_table.setItem(row, 1, size_item)
            self.files_table.setCellWidget(row, 2, remove_btn)

    def remove_file(self, row):
        if 0 <= row < len(self.selected_files):
            del self.selected_files[row]
            self.update_files_table()

    def clear_files(self):
        self.selected_files = []
        self.update_files_table()

    def start_scanning(self):
        if not self.selected_files:
            QMessageBox.warning(self, "تحذير / Warning", "يرجى اختيار الملفات أولاً / Please select files first")
            return
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        doc_type = self.doc_type_combo.currentText()
        supplier_name = self.supplier_input.text() or "Unknown"
        keywords = self.keywords_input.text()
        
        self.scan_thread = ScannerThread(
            self.archiving_service,
            self.selected_files,
            doc_type,
            supplier_name,
            keywords,
            self.current_user.get('id')
        )
        
        self.scan_thread.progress.connect(self.progress_bar.setValue)
        self.scan_thread.finished.connect(self.on_scanning_finished)
        self.scan_thread.start()

    def on_scanning_finished(self, data):
        self.progress_bar.setVisible(False)
        
        results = data['results']
        successful = sum(1 for r in results if r.get('success'))
        
        QMessageBox.information(
            self,
            "نجح المسح / Scanning Complete",
            f"تم أرشفة {successful}/{len(results)} ملف\n"
            f"Archived {successful}/{len(results)} files"
        )
        
        self.selected_files = []
        self.update_files_table()
        self.ocr_text.clear()
        self.keywords_input.clear()
