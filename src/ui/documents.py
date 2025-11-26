from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QDialog,
    QLabel,
    QLineEdit,
    QFormLayout,
    QMessageBox,
    QFrame,
    QGroupBox,
    QFileDialog,
    QCheckBox,
    QTextEdit
)
from PyQt6.QtGui import QFont, QDesktopServices
from PyQt6.QtCore import Qt, QUrl
from src.utils.localization import translator
from src.utils.document_service import DocumentService


class DocumentDialog(QDialog):
    def __init__(self, parent=None, metadata=None):
        super().__init__(parent)
        self.setWindowTitle(translator.translate('metadata'))
        self.resize(420, 260)
        layout = QVBoxLayout(self)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignRight)

        self.reference_input = QLineEdit()
        self.reference_input.setPlaceholderText(translator.translate('reference'))
        self.related_type_input = QLineEdit()
        self.related_type_input.setPlaceholderText(translator.translate('related_record'))
        self.related_id_input = QLineEdit()
        self.related_id_input.setPlaceholderText('ID')
        self.keywords_input = QTextEdit()
        self.keywords_input.setFixedHeight(60)
        self.secure_input = QCheckBox(translator.translate('secure'))

        form.addRow(translator.translate('reference'), self.reference_input)
        form.addRow(translator.translate('related_record'), self.related_type_input)
        form.addRow('ID', self.related_id_input)
        form.addRow(translator.translate('keywords'), self.keywords_input)
        form.addRow('', self.secure_input)

        layout.addLayout(form)

        button_row = QHBoxLayout()
        button_row.addStretch()
        save_btn = QPushButton(translator.translate('save'))
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton(translator.translate('cancel'))
        cancel_btn.clicked.connect(self.reject)
        button_row.addWidget(save_btn)
        button_row.addWidget(cancel_btn)
        layout.addLayout(button_row)

        if metadata:
            self.reference_input.setText(metadata.get('reference') or '')
            self.related_type_input.setText(metadata.get('related_type') or '')
            self.related_id_input.setText(str(metadata.get('related_id') or ''))
            self.keywords_input.setPlainText(metadata.get('keywords') or '')
            self.secure_input.setChecked(bool(metadata.get('secure')))

    def get_data(self):
        related_id_value = self.related_id_input.text().strip()
        try:
            related_id_parsed = int(related_id_value) if related_id_value else None
        except ValueError:
            related_id_parsed = None
        return {
            'reference': self.reference_input.text().strip() or None,
            'related_type': self.related_type_input.text().strip() or None,
            'related_id': related_id_parsed,
            'keywords': self.keywords_input.toPlainText().strip() or None,
            'secure': self.secure_input.isChecked()
        }


class DocumentDetailsDialog(QDialog):
    def __init__(self, metadata, parent=None):
        super().__init__(parent)
        self.metadata = metadata
        self.setWindowTitle(translator.translate('metadata'))
        self.resize(480, 320)
        layout = QVBoxLayout(self)

        info_layout = QFormLayout()
        info_layout.addRow(translator.translate('file_name'), QLabel(str(metadata.get('file_name') or '')))
        info_layout.addRow(translator.translate('reference'), QLabel(str(metadata.get('reference') or '')))
        info_layout.addRow(translator.translate('related_record'), QLabel(str(metadata.get('related_type') or '')))
        info_layout.addRow('ID', QLabel(str(metadata.get('related_id') or '')))
        info_layout.addRow(translator.translate('keywords'), QLabel(str(metadata.get('keywords') or '')))
        info_layout.addRow(translator.translate('size'), QLabel(str(metadata.get('file_size') or '')))
        info_layout.addRow(translator.translate('secure'), QLabel('✔' if metadata.get('secure') else '✖'))
        info_layout.addRow(translator.translate('date'), QLabel(str(metadata.get('scan_date') or '')))
        layout.addLayout(info_layout)

        button_row = QHBoxLayout()
        open_btn = QPushButton(translator.translate('view'))
        open_btn.clicked.connect(self.open_file)
        button_row.addWidget(open_btn)
        button_row.addStretch()
        close_btn = QPushButton(translator.translate('close') if translator.translate('close') != 'close' else 'Fermer')
        close_btn.clicked.connect(self.accept)
        button_row.addWidget(close_btn)
        layout.addLayout(button_row)

    def open_file(self):
        path = self.metadata.get('storage_path')
        if path and Path(path).exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))
        else:
            QMessageBox.warning(self, translator.translate('view'), translator.translate('file_not_found') if translator.translate('file_not_found') != 'file_not_found' else 'File not found')


class DocumentsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.document_service = DocumentService(db)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        header_layout = QHBoxLayout()
        title = QLabel("📂 " + translator.translate('documents'))
        title.setFont(QFont('Segoe UI', 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #6366f1; margin-bottom: 10px;")
        header_layout.addWidget(title)
        header_layout.addStretch()

        actions_group = QGroupBox()
        actions_group.setStyleSheet("""
            QGroupBox {
                border: none;
                background-color: transparent;
            }
        """)
        actions_layout = QHBoxLayout(actions_group)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(10)

        self.upload_btn = QPushButton("📁 " + translator.translate('upload'))
        self.upload_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.upload_btn.setMinimumSize(140, 40)
        self.upload_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """)
        self.upload_btn.clicked.connect(self.upload_document)
        actions_layout.addWidget(self.upload_btn)

        self.view_btn = QPushButton("👁️ " + translator.translate('view'))
        self.view_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.view_btn.setMinimumSize(120, 40)
        self.view_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        self.view_btn.clicked.connect(self.view_document)
        actions_layout.addWidget(self.view_btn)

        self.edit_btn = QPushButton("✏️ " + translator.translate('edit'))
        self.edit_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.edit_btn.setMinimumSize(120, 40)
        self.edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #8e44ad;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7d3c98;
            }
            QPushButton:pressed {
                background-color: #6c3483;
            }
        """)
        self.edit_btn.clicked.connect(self.edit_document)
        actions_layout.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("🗑️ " + translator.translate('delete'))
        self.delete_btn.setFont(QFont('Segoe UI', 10, QFont.Weight.Bold))
        self.delete_btn.setMinimumSize(120, 40)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_document)
        actions_layout.addWidget(self.delete_btn)

        header_layout.addWidget(actions_group)
        layout.addLayout(header_layout)

        table_frame = QFrame()
        table_frame.setFrameStyle(QFrame.Shape.Box)
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e1e8ed;
                border-radius: 10px;
                padding: 5px;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(10, 10, 10, 10)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'ID',
            translator.translate('file_name'),
            translator.translate('reference'),
            translator.translate('related_record'),
            'ID',
            translator.translate('size'),
            translator.translate('secure'),
            translator.translate('date')
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                gridline-color: #e5e7eb;
                border: none;
                border-radius: 8px;
                selection-background-color: #e0e7ff;
                selection-color: #6366f1;
                font-size: 13px;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #e0e7ff,
                                          stop:1 rgba(99, 102, 241, 0.08));
                color: #6366f1;
                padding: 15px;
                border: none;
                border-bottom: 2px solid #6366f1;
                font-weight: bold;
                font-size: 13px;
            }
            QTableWidget::item {
                padding: 15px;
                border-bottom: 1px solid #f3f4f6;
            }
            QTableWidget::item:selected {
                background-color: #e0e7ff;
                color: #6366f1;
            }
        """)
        table_layout.addWidget(self.table)
        layout.addWidget(table_frame)

        self.setLayout(layout)
        self.load_data()

    def load_data(self):
        documents = self.document_service.fetch_documents()
        self.table.setRowCount(len(documents))
        for row, document in enumerate(documents):
            self.table.setItem(row, 0, QTableWidgetItem(str(document['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(document['file_name'] or '')))
            self.table.setItem(row, 2, QTableWidgetItem(str(document['reference'] or '')))
            self.table.setItem(row, 3, QTableWidgetItem(str(document['related_type'] or '')))
            self.table.setItem(row, 4, QTableWidgetItem(str(document['related_id'] or '')))
            size_value = document['file_size'] or 0
            size_text = f"{round(size_value / 1024, 2)} KB" if size_value else ''
            self.table.setItem(row, 5, QTableWidgetItem(size_text))
            self.table.setItem(row, 6, QTableWidgetItem('✔' if document['secure'] else '✖'))
            self.table.setItem(row, 7, QTableWidgetItem(str(document['scan_date'] or '')))
        self.table.resizeColumnsToContents()

    def upload_document(self):
        file_path, _ = QFileDialog.getOpenFileName(self, translator.translate('upload'), '', 'All Files (*.*)')
        if not file_path:
            return
        dialog = DocumentDialog(self)
        if dialog.exec() != QDialog.Accepted:
            return
        data = dialog.get_data()
        success, result = self.document_service.save_document_from_path(
            file_path,
            reference=data['reference'],
            related_type=data['related_type'],
            related_id=data['related_id'],
            keywords=data['keywords'],
            secure=data['secure'],
            scanned_by=None,
            mime_type=None,
            ocr_text=None
        )
        if success:
            QMessageBox.information(self, translator.translate('upload'), translator.translate('save'))
            self.load_data()
        else:
            QMessageBox.critical(self, translator.translate('upload'), str(result))

    def get_selected_document_id(self):
        selected = self.table.currentRow()
        if selected < 0:
            return None
        item = self.table.item(selected, 0)
        if not item:
            return None
        try:
            return int(item.text())
        except ValueError:
            return None

    def view_document(self):
        document_id = self.get_selected_document_id()
        if not document_id:
            QMessageBox.warning(self, translator.translate('view'), translator.translate('select_record') if translator.translate('select_record') != 'select_record' else 'Select a record')
            return
        metadata = self.document_service.fetch_document(document_id)
        if not metadata:
            QMessageBox.warning(self, translator.translate('view'), translator.translate('record_not_found') if translator.translate('record_not_found') != 'record_not_found' else 'Record not found')
            return
        dialog = DocumentDetailsDialog(metadata, self)
        dialog.exec()

    def edit_document(self):
        document_id = self.get_selected_document_id()
        if not document_id:
            QMessageBox.warning(self, translator.translate('edit'), translator.translate('select_record') if translator.translate('select_record') != 'select_record' else 'Select a record')
            return
        metadata = self.document_service.fetch_document(document_id)
        if not metadata:
            QMessageBox.warning(self, translator.translate('edit'), translator.translate('record_not_found') if translator.translate('record_not_found') != 'record_not_found' else 'Record not found')
            return
        dialog = DocumentDialog(self, metadata)
        if dialog.exec() != QDialog.Accepted:
            return
        data = dialog.get_data()
        success = self.document_service.update_document(document_id, data['reference'], data['keywords'], data['secure'])
        if success:
            QMessageBox.information(self, translator.translate('edit'), translator.translate('save'))
            self.load_data()
        else:
            QMessageBox.critical(self, translator.translate('edit'), 'Error')

    def delete_document(self):
        document_id = self.get_selected_document_id()
        if not document_id:
            QMessageBox.warning(self, translator.translate('delete'), translator.translate('select_record') if translator.translate('select_record') != 'select_record' else 'Select a record')
            return
        confirm = QMessageBox.question(
            self,
            translator.translate('delete'),
            translator.translate('confirm') if translator.translate('confirm') != 'confirm' else 'Confirm deletion?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        success = self.document_service.soft_delete_document(document_id)
        if success:
            QMessageBox.information(self, translator.translate('delete'), translator.translate('delete'))
            self.load_data()
        else:
            QMessageBox.critical(self, translator.translate('delete'), 'Error')
