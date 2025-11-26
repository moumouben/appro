import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


class EmailService:
    def __init__(self, smtp_server='smtp.gmail.com', smtp_port=587,
                 sender_email='', sender_password=''):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password

    def send_email(self, recipient_email, subject, body, is_html=False):
        """إرسال بريد إلكتروني"""
        try:
            if not self.sender_email or not self.sender_password:
                return False, 'بيانات البريد الإلكتروني غير مُعدّة'
            
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = recipient_email
            
            if is_html:
                part = MIMEText(body, "html", "utf-8")
            else:
                part = MIMEText(body, "plain", "utf-8")
            
            message.attach(part)
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient_email, message.as_string())
            
            return True, 'تم إرسال البريد بنجاح'
        
        except Exception as e:
            return False, f'خطأ إرسال البريد: {str(e)}'

    def send_approval_notification(self, recipient_email, doc_type, doc_number, doc_amount):
        """إشعار الموافقة"""
        subject = f"طلب موافقة جديد - {doc_type}"
        
        body_html = f"""
        <html dir="rtl">
        <body style="font-family: Arial; text-align: right;">
            <h2>طلب موافقة جديد</h2>
            <p>لديك طلب موافقة جديد ينتظر:</p>
            <table style="border-collapse: collapse; width: 100%;">
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>نوع الوثيقة</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{doc_type}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>الرقم</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{doc_number}</td>
                </tr>
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>المبلغ</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{doc_amount:.2f} دج</td>
                </tr>
            </table>
            <p style="margin-top: 20px; color: #666;">
                يرجى تسجيل الدخول إلى النظام للموافقة أو الرفض
            </p>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, body_html, is_html=True)

    def send_low_stock_alert(self, recipient_email, articles):
        """تنبيه المخزون المنخفض"""
        subject = "تنبيه: مواد برقم المخزون منخفض"
        
        table_rows = ""
        for article in articles:
            table_rows += f"""
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd;">{article['code']}</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{article['nom']}</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{article['stock_actuel']}</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{article['stock_min']}</td>
            </tr>
            """
        
        body_html = f"""
        <html dir="rtl">
        <body style="font-family: Arial; text-align: right;">
            <h2 style="color: #ff6600;">تنبيه: مواد برقم المخزون منخفض</h2>
            <table style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr style="background-color: #ff6600; color: white;">
                        <th style="padding: 10px; border: 1px solid #ddd;">الكود</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">اسم المادة</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">المخزون الحالي</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">الحد الأدنى</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows}
                </tbody>
            </table>
            <p style="margin-top: 20px; color: #666;">
                يرجى مراجعة المخزون وتقديم طلبات جديدة عند الحاجة.
            </p>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, body_html, is_html=True)

    def send_delivery_notification(self, recipient_email, po_number, supplier_name, items_count):
        """إشعار الاستقبال"""
        subject = f"إشعار استقبال - أمر الشراء {po_number}"
        
        body_html = f"""
        <html dir="rtl">
        <body style="font-family: Arial; text-align: right;">
            <h2 style="color: #10b981;">تم استقبال البضائع</h2>
            <table style="border-collapse: collapse; width: 100%;">
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>رقم أمر الشراء</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{po_number}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>المورد</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{supplier_name}</td>
                </tr>
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>عدد المواد</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{items_count}</td>
                </tr>
            </table>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, body_html, is_html=True)

    def send_invoice_alert(self, recipient_email, invoice_number, amount, due_date):
        """إشعار الفاتورة"""
        subject = f"فاتورة جديدة - {invoice_number}"
        
        body_html = f"""
        <html dir="rtl">
        <body style="font-family: Arial; text-align: right;">
            <h2>فاتورة جديدة</h2>
            <table style="border-collapse: collapse; width: 100%;">
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>رقم الفاتورة</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{invoice_number}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>المبلغ</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{amount:.2f} دج</td>
                </tr>
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>تاريخ الاستحقاق</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{due_date}</td>
                </tr>
            </table>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, body_html, is_html=True)

    def send_overdue_alert(self, recipient_email, invoice_number, amount, days_overdue):
        """تنبيه الفواتير المتأخرة"""
        subject = f"تنبيه: فاتورة متأخرة - {invoice_number}"
        
        body_html = f"""
        <html dir="rtl">
        <body style="font-family: Arial; text-align: right;">
            <h2 style="color: #ef4444;">تنبيه: فاتورة متأخرة</h2>
            <table style="border-collapse: collapse; width: 100%;">
                <tr style="background-color: #ffe0e0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>رقم الفاتورة</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{invoice_number}</td>
                </tr>
                <tr style="background-color: #ffe0e0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>المبلغ</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{amount:.2f} دج</td>
                </tr>
                <tr style="background-color: #ffe0e0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>التأخير</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{days_overdue} أيام</td>
                </tr>
            </table>
            <p style="margin-top: 20px; color: #ef4444; font-weight: bold;">
                يرجى تسديد الفاتورة في أقرب وقت ممكن.
            </p>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, body_html, is_html=True)

    def send_maintenance_reminder(self, recipient_email, equipment_name, maintenance_date):
        """تذكير الصيانة"""
        subject = f"تذكير: صيانة {equipment_name}"
        
        body_html = f"""
        <html dir="rtl">
        <body style="font-family: Arial; text-align: right;">
            <h2 style="color: #0066cc;">تذكير الصيانة</h2>
            <p>يرجى القيام بصيانة المعدة في الموعد المحدد:</p>
            <table style="border-collapse: collapse; width: 100%;">
                <tr style="background-color: #f0f0f0;">
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>المعدة</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{equipment_name}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #ddd;"><strong>تاريخ الصيانة</strong></td>
                    <td style="padding: 10px; border: 1px solid #ddd;">{maintenance_date}</td>
                </tr>
            </table>
        </body>
        </html>
        """
        
        return self.send_email(recipient_email, subject, body_html, is_html=True)
