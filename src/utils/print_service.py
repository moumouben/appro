"""
خدمة الطباعة وإنشاء PDF
Print Service and PDF Generation
"""

from PyQt6.QtWidgets import QMessageBox, QFileDialog
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtGui import QTextDocument, QPageSize, QPageLayout
from PyQt6.QtCore import QMarginsF
from datetime import datetime
import re
from src.utils.localization import translator
import os


class PrintService:
    """خدمة الطباعة الشاملة"""
    
    def __init__(self, parent=None):
        self.parent = parent
        self.company_name = "ETUSAT"
        self.company_address = "Algeria"
        
    def print_table_data(self, title, headers, data, show_dialog=True):
        """
        طباعة بيانات جدول
        Print table data
        
        Args:
            title: عنوان التقرير
            headers: قائمة عناوين الأعمدة
            data: قائمة الصفوف (كل صف هو قائمة من القيم)
            show_dialog: إظهار نافذة الطباعة
        """
        try:
            # إنشاء HTML للطباعة
            html = self._generate_table_html(title, headers, data)
            
            # إنشاء مستند نصي
            document = QTextDocument()
            document.setHtml(html)
            
            # إعداد الطابعة
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            printer.setPageOrientation(QPageLayout.Orientation.Portrait)
            printer.setPageMargins(QMarginsF(15, 15, 15, 15), QPageLayout.Unit.Millimeter)
            
            if show_dialog:
                # إظهار نافذة الطباعة
                dialog = QPrintDialog(printer, self.parent)
                if dialog.exec() != QPrintDialog.Accepted:
                    return False
            
            # طباعة المستند
            document.print(printer)
            
            if self.parent:
                QMessageBox.information(self.parent, "✅ نجح", 
                                      "تمت الطباعة بنجاح!\nPrint completed successfully!")
            return True
            
        except Exception as e:
            if self.parent:
                QMessageBox.critical(self.parent, "❌ خطأ", 
                                   f"فشلت الطباعة!\nPrint failed!\n\n{str(e)}")
            return False
    
    def export_to_pdf(self, title, headers, data, filename=None, show_dialog=True):
        """
        تصدير إلى PDF
        Export to PDF

        Args:
            title: عنوان التقرير
            headers: قائمة عناوين الأعمدة
            data: قائمة الصفوف
            filename: اسم الملف (اختياري)
            show_dialog: إظهار نافذة الحفظ
        """
        try:
            # اختيار مكان الحفظ
            if not filename and show_dialog:
                filename, _ = QFileDialog.getSaveFileName(
                    self.parent,
                    "حفظ PDF - Save PDF",
                    f"{title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    "PDF Files (*.pdf)"
                )

                if not filename:
                    return False
            elif not filename:
                # إنشاء اسم ملف افتراضي
                filename = f"{title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            # إنشاء HTML
            html = self._generate_table_html(title, headers, data)
            
            # إنشاء مستند
            document = QTextDocument()
            document.setHtml(html)
            
            # إعداد الطابعة للـ PDF
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            printer.setPageOrientation(QPageLayout.Orientation.Portrait)
            printer.setPageMargins(QMarginsF(15, 15, 15, 15), QPageLayout.Unit.Millimeter)
            
            # إنشاء PDF
            document.print(printer)
            
            if self.parent:
                QMessageBox.information(self.parent, "✅ نجح", 
                                      f"تم حفظ PDF بنجاح!\nPDF saved successfully!\n\n{filename}")
            return True
            
        except Exception as e:
            print(f"PDF Export Error: {str(e)}")  # للتصحيح
            import traceback
            traceback.print_exc()  # طباعة التتبع الكامل
            if self.parent:
                QMessageBox.critical(self.parent, "❌ خطأ",
                                   f"فشل حفظ PDF!\nPDF save failed!\n\n{str(e)}")
            return False
    
    def _generate_table_html(self, title, headers, data):
        """إنشاء HTML للجدول"""
        
        # رأس الصفحة
        html = f"""
        <!DOCTYPE html>
        <html dir="rtl">
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{
                    margin: 15mm;
                }}
                body {{
                    font-family: 'Arial', 'Segoe UI', sans-serif;
                    direction: rtl;
                    margin: 0;
                    padding: 20px;
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                    border-bottom: 3px solid #6366f1;
                    padding-bottom: 15px;
                }}
                .company-name {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #6366f1;
                    margin-bottom: 5px;
                }}
                .report-title {{
                    font-size: 20px;
                    font-weight: bold;
                    color: #333;
                    margin: 10px 0;
                }}
                .report-date {{
                    font-size: 12px;
                    color: #666;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                    font-size: 11px;
                }}
                th {{
                    background-color: #6366f1;
                    color: white;
                    padding: 12px 8px;
                    text-align: center;
                    font-weight: bold;
                    border: 1px solid #4f46e5;
                }}
                td {{
                    padding: 10px 8px;
                    border: 1px solid #ddd;
                    text-align: center;
                }}
                tr:nth-child(even) {{
                    background-color: #f8f9fa;
                }}
                tr:hover {{
                    background-color: #e8eaf6;
                }}
                .footer {{
                    margin-top: 30px;
                    text-align: center;
                    font-size: 10px;
                    color: #666;
                    border-top: 1px solid #ddd;
                    padding-top: 10px;
                }}
                .page-number {{
                    text-align: center;
                    font-size: 10px;
                    color: #999;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="company-name">{self.company_name}</div>
                <div class="report-title">{title}</div>
                <div class="report-date">
                    التاريخ: {datetime.now().strftime('%Y-%m-%d')} | 
                    الوقت: {datetime.now().strftime('%H:%M:%S')}
                </div>
            </div>
            
            <table>
                <thead>
                    <tr>
        """
        
        # إضافة العناوين
        for header in headers:
            html += f"<th>{header}</th>"
        
        html += """
                    </tr>
                </thead>
                <tbody>
        """
        
        # إضافة البيانات
        for row in data:
            html += "<tr>"
            for cell in row:
                # تحويل القيمة إلى نص وتنظيفها
                cell_value = str(cell) if cell is not None else "-"
                # نزيل أي وسم HTML من النص للتعرّف على القيمة الرقمية الحقيقية
                clean_value = re.sub(r'<.*?>', '', cell_value).strip()
                # إذا كانت العملة أو رقم (حتى لو توجد داخل تنسيق HTML مثل <b>), اجعل المحاذاة يمين
                is_numeric = False
                try:
                    # إزالة الفواصل والمسافات لتحسين التحقق
                    normalized = clean_value.replace(',', '').replace(' ', '')
                    if normalized.endswith('DZD'):
                        is_numeric = True
                    else:
                        is_numeric = bool(re.match(r'^[-+]?\d+(?:\.\d+)?$', normalized))
                except Exception:
                    is_numeric = False

                if is_numeric or 'DZD' in clean_value:
                    html += f"<td style=\"text-align: right\">{cell_value}</td>"
                else:
                    html += f"<td>{cell_value}</td>"
            html += "</tr>"
        
        # إغلاق الجدول
        html += """
                </tbody>
            </table>
            
            <div class="footer">
                <p>تم الإنشاء بواسطة نظام إدارة التزويد - ETUSAT Supply Management System</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def print_supplier_report(self, db):
        """طباعة تقرير الموردين"""
        suppliers = db.get_fournisseurs(actif_only=False)
        
        headers = [
            translator.translate('id') if hasattr(translator, 'translate') else 'ID',
            translator.translate('name'),
            translator.translate('address'),
            translator.translate('phone'),
            translator.translate('email'),
            translator.translate('contact_person'),
            translator.translate('active')
        ]
        data = []
        
        for supplier in suppliers:
            data.append([
                supplier['id'],
                supplier['nom'],
                supplier['adresse'] or '-',
                supplier['telephone'] or '-',
                supplier['email'] or '-',
                supplier['contact_person'] or '-',
                'نعم' if supplier['actif'] else 'لا'
            ])
        
        return self.print_table_data("تقرير الموردين - Suppliers Report", headers, data)
    
    def print_articles_report(self, db):
        """طباعة تقرير المواد"""
        articles = db.get_articles(actif_only=False)

        headers = [
            translator.translate('code'),
            translator.translate('name'),
            translator.translate('unit'),
            translator.translate('current_stock'),
            translator.translate('min_stock'),
            translator.translate('max_stock'),
            translator.translate('unit_price'),
            translator.translate('price_total'),
            translator.translate('supplier')
        ]
        data = []
        total_value = 0

        for article in articles:
            prix_unitaire = article['prix_unitaire'] or 0
            stock_actuel = article['stock_actuel'] or 0
            prix_total = prix_unitaire * stock_actuel
            total_value += prix_total

            data.append([
                article['code'],
                article['nom'],
                article['unite'],
                stock_actuel,
                article['stock_min'],
                article['stock_max'],
                f"{prix_unitaire:.2f} DZD",
                f"{prix_total:.2f} DZD",
                article['fournisseur_nom'] or '-'
            ])

        # إضافة صف الإجمالي
        data.append([
            '',
            '',
            '',
            '',
            '',
            '',
            '<b>الإجمالي / Total:</b>',
            f"<b>{total_value:.2f} DZD</b>",
            ''
        ])

        return self.print_table_data("تقرير المواد - Articles Report", headers, data)
    
    def print_orders_report(self, db):
        """طباعة تقرير أوامر الشراء"""
        orders = db.get_bons_commande()
        
        headers = [
            translator.translate('id') if hasattr(translator, 'translate') else 'ID',
            translator.translate('supplier'),
            translator.translate('date'),
            translator.translate('reception_date'),
            translator.translate('status'),
            translator.translate('total')
        ]
        data = []
        
        for order in orders:
            data.append([
                order['id'],
                order['fournisseur_nom'],
                order['date_commande'],
                order['date_livraison_prevue'] or '-',
                order['statut'],
                f"{order['total']:.2f} {order['devise'] if order['devise'] else 'DZD'}"
            ])
        
        return self.print_table_data("تقرير أوامر الشراء - Purchase Orders Report", headers, data)

