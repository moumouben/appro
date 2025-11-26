import os
import re
from datetime import datetime
from pathlib import Path

try:
    import pytesseract
    from PIL import Image
    import pdf2image
    HAS_TESSERACT = True
except ImportError:
    HAS_TESSERACT = False


class OCRService:
    def __init__(self, tesseract_path=None):
        self.tesseract_path = tesseract_path
        if HAS_TESSERACT and tesseract_path:
            pytesseract.pytesseract.pytesseract_cmd = tesseract_path
        self.supported_languages = ['ara', 'fra', 'eng']

    def extract_text_from_image(self, image_path, language='ara+fra+eng'):
        if not HAS_TESSERACT:
            return self._mock_extraction(image_path)
        
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang=language)
            return text
        except Exception as e:
            return f"Error extracting text: {str(e)}"

    def extract_text_from_pdf(self, pdf_path, language='ara+fra+eng'):
        if not HAS_TESSERACT:
            return self._mock_extraction(pdf_path)
        
        try:
            pages = pdf2image.convert_from_path(pdf_path)
            all_text = []
            
            for page_num, page in enumerate(pages):
                text = pytesseract.image_to_string(page, lang=language)
                all_text.append(f"--- Page {page_num + 1} ---\n{text}")
            
            return "\n".join(all_text)
        except Exception as e:
            return f"Error extracting text from PDF: {str(e)}"

    def extract_invoice_data(self, ocr_text):
        """استخراج البيانات من فاتورة (رقم، تاريخ، مبلغ، مورد)"""
        data = {
            'invoice_number': None,
            'date': None,
            'amount': None,
            'supplier': None,
            'confidence': 0.0
        }
        
        lines = ocr_text.split('\n')
        
        for line in lines:
            if not data['invoice_number']:
                invoice_match = re.search(r'(?:Facture|Invoice|رقم الفاتورة)[:\s#]*(\w+[\d-]+)', line, re.IGNORECASE)
                if invoice_match:
                    data['invoice_number'] = invoice_match.group(1)
            
            if not data['date']:
                date_match = re.search(r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})', line)
                if date_match:
                    data['date'] = date_match.group(1)
            
            if not data['amount']:
                amount_match = re.search(r'(?:Total|Montant|المجموع)[:\s]*(\d+\.?\d*)', line, re.IGNORECASE)
                if amount_match:
                    data['amount'] = float(amount_match.group(1))
        
        if any([data['invoice_number'], data['date'], data['amount']]):
            data['confidence'] = 0.6
        
        return data

    def _mock_extraction(self, file_path):
        return f"Mock extraction from {Path(file_path).name}"

    def validate_scan_quality(self, image_path, min_confidence=0.5):
        """التحقق من جودة المسح الضوئي"""
        try:
            image = Image.open(image_path)
            width, height = image.size
            
            if width < 800 or height < 600:
                return False, "Image resolution too low"
            
            return True, "Scan quality acceptable"
        except Exception as e:
            return False, str(e)
