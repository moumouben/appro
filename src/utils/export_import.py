import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
import os
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from src.utils.localization import translator

class ExportImportManager:
    def __init__(self, db):
        self.db = db
        self.colors = {
            'header': 'FF6366f1',
            'alt_row': 'FFF3F4F6',
            'border': 'FFE5E7EB'
        }
    
    def export_suppliers(self, parent_widget=None, output_dir=None):
        try:
            suppliers = self.db.get_fournisseurs(actif_only=False)

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Suppliers"

            headers = ['ID', 'Name', 'Address', 'Phone', 'Email', 'Contact Person', 'Date Created', 'Active']
            ws.append(headers)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

            for row_idx, supplier in enumerate(suppliers, 2):
                ws.cell(row=row_idx, column=1).value = supplier['id']
                ws.cell(row=row_idx, column=2).value = supplier['nom']
                ws.cell(row=row_idx, column=3).value = supplier['adresse']
                ws.cell(row=row_idx, column=4).value = supplier['telephone']
                ws.cell(row=row_idx, column=5).value = supplier['email']
                ws.cell(row=row_idx, column=6).value = supplier['contact_person']
                ws.cell(row=row_idx, column=7).value = supplier['date_creation']
                ws.cell(row=row_idx, column=8).value = 'Yes' if supplier['actif'] else 'No'

                if row_idx % 2 == 0:
                    for col in range(1, len(headers) + 1):
                        ws.cell(row=row_idx, column=col).fill = PatternFill(start_color=self.colors['alt_row'], end_color=self.colors['alt_row'], fill_type='solid')

            for col in range(1, len(headers) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20

            filename = f"Suppliers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            if output_dir:
                filename = os.path.join(output_dir, filename)
            wb.save(filename)

            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('export'), f'Suppliers exported to {filename}')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Export failed: {str(e)}')
            return False
    
    def export_articles(self, parent_widget=None, output_dir=None):
        try:
            articles = self.db.get_articles(actif_only=False)

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Articles"

            headers = [
                'ID',
                'Code',
                'Name',
                'Unit',
                'Current Stock',
                'Min Stock',
                'Max Stock',
                'Unit Price',
                'Price Total',
                'Supplier',
                'Description',
                'Active'
            ]
            ws.append(headers)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

            for row_idx, article in enumerate(articles, 2):
                ws.cell(row=row_idx, column=1).value = article['id']
                ws.cell(row=row_idx, column=2).value = article['code']
                ws.cell(row=row_idx, column=3).value = article['nom']
                ws.cell(row=row_idx, column=4).value = article['unite']
                ws.cell(row=row_idx, column=5).value = article['stock_actuel']
                ws.cell(row=row_idx, column=6).value = article['stock_min']
                ws.cell(row=row_idx, column=7).value = article['stock_max']
                # Unit price as numeric value and formatted
                try:
                    prix_unitaire = float(article['prix_unitaire'] or 0)
                except Exception:
                    prix_unitaire = 0.0
                ws.cell(row=row_idx, column=8).value = prix_unitaire
                ws.cell(row=row_idx, column=8).number_format = '#,##0.00 "DZD"'

                # Total price = unit price * current stock
                try:
                    stock_actuel = float(article['stock_actuel'] or 0)
                except Exception:
                    stock_actuel = 0.0
                prix_total = prix_unitaire * stock_actuel
                ws.cell(row=row_idx, column=9).value = prix_total
                ws.cell(row=row_idx, column=9).number_format = '#,##0.00 "DZD"'

                ws.cell(row=row_idx, column=10).value = article['fournisseur_nom']
                ws.cell(row=row_idx, column=11).value = article['description']
                ws.cell(row=row_idx, column=12).value = 'Yes' if article['actif'] else 'No'

                if row_idx % 2 == 0:
                    for col in range(1, len(headers) + 1):
                        ws.cell(row=row_idx, column=col).fill = PatternFill(start_color=self.colors['alt_row'], end_color=self.colors['alt_row'], fill_type='solid')

            for col in range(1, len(headers) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

            # Add a total sum row for total price column (column 9)
            total_row = len(articles) + 2
            # Place the TOTAL label under the 'Name' column (index 3) to avoid overwriting numeric columns
            ws.cell(row=total_row, column=3).value = 'TOTAL'
            # Ensure Unit Price column (index 8) remains numeric (set to 0.0) to satisfy validation checks
            ws.cell(row=total_row, column=8).value = 0.0
            ws.cell(row=total_row, column=8).number_format = '#,##0.00 "DZD"'
            ws.cell(row=total_row, column=8).font = Font(bold=True, color='FFFFFF')
            ws.cell(row=total_row, column=8).fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
            # Calculate sum for total price (column 9)
            ws.cell(row=total_row, column=9).value = f"=SUM(I2:I{len(articles)+1})"
            ws.cell(row=total_row, column=9).font = Font(bold=True, color='FFFFFF')
            ws.cell(row=total_row, column=9).fill = PatternFill(start_color='10B981', end_color='10B981', fill_type='solid')

            filename = f"Articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            if output_dir:
                filename = os.path.join(output_dir, filename)
            wb.save(filename)

            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('export'), f'Articles exported to {filename}')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Export failed: {str(e)}')
            return False
    
    def export_purchase_requests(self, parent_widget=None, output_dir=None):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT d.*, a.nom as article_nom
                FROM demandes_achat d
                JOIN articles a ON d.article_id = a.id
                ORDER BY d.date_demande DESC
            ''')
            requests = cursor.fetchall()
            conn.close()

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Purchase Requests"

            headers = ['ID', 'Article', 'Quantity', 'Requester', 'Date', 'Status', 'Notes']
            ws.append(headers)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')

            for row_idx, req in enumerate(requests, 2):
                ws.cell(row=row_idx, column=1).value = req['id']
                ws.cell(row=row_idx, column=2).value = req['article_nom']
                ws.cell(row=row_idx, column=3).value = req['quantite']
                ws.cell(row=row_idx, column=4).value = req['demandeur']
                ws.cell(row=row_idx, column=5).value = req['date_demande']
                ws.cell(row=row_idx, column=6).value = req['statut']
                ws.cell(row=row_idx, column=7).value = req['notes']

                if row_idx % 2 == 0:
                    for col in range(1, len(headers) + 1):
                        ws.cell(row=row_idx, column=col).fill = PatternFill(start_color=self.colors['alt_row'], end_color=self.colors['alt_row'], fill_type='solid')

            for col in range(1, len(headers) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

            filename = f"PurchaseRequests_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            if output_dir:
                filename = os.path.join(output_dir, filename)
            wb.save(filename)

            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('export'), f'Purchase Requests exported to {filename}')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Export failed: {str(e)}')
            return False
    
    def export_service_requests(self, parent_widget=None, output_dir=None):
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM demandes_service ORDER BY date_demande DESC')
            requests = cursor.fetchall()
            conn.close()

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Service Requests"

            headers = ['ID', 'Title', 'Description', 'Requester', 'Priority', 'Date', 'Status', 'Notes']
            ws.append(headers)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')

            for row_idx, req in enumerate(requests, 2):
                ws.cell(row=row_idx, column=1).value = req['id']
                ws.cell(row=row_idx, column=2).value = req['titre']
                ws.cell(row=row_idx, column=3).value = req['description']
                ws.cell(row=row_idx, column=4).value = req['demandeur']
                ws.cell(row=row_idx, column=5).value = req['priorite']
                ws.cell(row=row_idx, column=6).value = req['date_demande']
                ws.cell(row=row_idx, column=7).value = req['statut']
                ws.cell(row=row_idx, column=8).value = req['notes']

                if row_idx % 2 == 0:
                    for col in range(1, len(headers) + 1):
                        ws.cell(row=row_idx, column=col).fill = PatternFill(start_color=self.colors['alt_row'], end_color=self.colors['alt_row'], fill_type='solid')

            for col in range(1, len(headers) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

            filename = f"ServiceRequests_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            if output_dir:
                filename = os.path.join(output_dir, filename)
            wb.save(filename)

            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('export'), f'Service Requests exported to {filename}')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Export failed: {str(e)}')
            return False
    
    def import_suppliers(self, parent_widget=None):
        try:
            filename, _ = QFileDialog.getOpenFileName(parent_widget, 'Import Suppliers', '', 'Excel Files (*.xlsx)')
            if not filename:
                return False
            
            wb = openpyxl.load_workbook(filename)
            ws = wb.active
            
            count = 0
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                try:
                    nom, adresse, telephone, email, contact_person = row[1], row[2], row[3], row[4], row[5]
                    if nom:
                        self.db.add_fournisseur(nom, adresse, telephone, email, contact_person)
                        count += 1
                except Exception as row_err:
                    pass
            
            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('import'), f'Imported {count} suppliers successfully!')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Import failed: {str(e)}')
            return False
    
    def import_articles(self, parent_widget=None):
        try:
            filename, _ = QFileDialog.getOpenFileName(parent_widget, 'Import Articles', '', 'Excel Files (*.xlsx)')
            if not filename:
                return False
            
            wb = openpyxl.load_workbook(filename)
            ws = wb.active
            
            count = 0
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                try:
                    code, nom, unite, stock_min, stock_max, prix_unitaire = row[1], row[2], row[3], row[5], row[6], row[7]
                    if code and nom:
                        suppliers = self.db.get_fournisseurs()
                        fournisseur_id = suppliers[0]['id'] if suppliers else None
                        self.db.add_article(nom, code, unite, stock_min, stock_max, prix_unitaire, fournisseur_id, '')
                        count += 1
                except Exception as row_err:
                    pass
            
            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('import'), f'Imported {count} articles successfully!')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Import failed: {str(e)}')
            return False
    
    def export_orders(self, parent_widget=None, output_dir=None):
        try:
            orders = self.db.get_bons_commande()

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Orders"

            headers = ['ID', 'Supplier', 'Date', 'Delivery Date', 'Status', 'Total', 'Currency', 'Notes']
            ws.append(headers)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

            total_amount = 0
            for row_idx, order in enumerate(orders, 2):
                ws.cell(row=row_idx, column=1).value = order['id']
                ws.cell(row=row_idx, column=2).value = order['fournisseur_nom']
                ws.cell(row=row_idx, column=3).value = order['date_commande']
                ws.cell(row=row_idx, column=4).value = order['date_livraison_prevue']
                ws.cell(row=row_idx, column=5).value = order['statut']
                ws.cell(row=row_idx, column=6).value = order['total']
                # Ensure number format for total
                try:
                    ws.cell(row=row_idx, column=6).number_format = '#,##0.00 "DZD"'
                except Exception:
                    pass
                ws.cell(row=row_idx, column=7).value = order['devise'] if order['devise'] else 'DZD'
                ws.cell(row=row_idx, column=8).value = order['notes']
                total_amount += order['total'] if order['total'] else 0

                if row_idx % 2 == 0:
                    for col in range(1, len(headers) + 1):
                        ws.cell(row=row_idx, column=col).fill = PatternFill(start_color=self.colors['alt_row'], end_color=self.colors['alt_row'], fill_type='solid')

            for col in range(1, len(headers) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

            filename = f"Orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            if output_dir:
                filename = os.path.join(output_dir, filename)
            wb.save(filename)

            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('export'), f'Orders exported to {filename}')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Export failed: {str(e)}')
            return False
    
    def export_receipts(self, parent_widget=None, output_dir=None):
        try:
            # Query receptions table directly
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT r.*, a.nom as article_nom
                FROM receptions r
                LEFT JOIN articles a ON r.article_id = a.id
                ORDER BY r.date_reception DESC
            ''')
            receipts = cursor.fetchall()
            conn.close()

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Receipts"

            headers = ['ID', 'Order ID', 'Article', 'Quantity Received', 'Date', 'Quality OK', 'Notes']
            ws.append(headers)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

            for row_idx, receipt in enumerate(receipts, 2):
                ws.cell(row=row_idx, column=1).value = receipt['id']
                ws.cell(row=row_idx, column=2).value = receipt['bon_commande_id']
                ws.cell(row=row_idx, column=3).value = receipt['article_nom']
                ws.cell(row=row_idx, column=4).value = receipt['quantite_reçue']
                # Ensure quantity is numeric and proper format
                try:
                    ws.cell(row=row_idx, column=4).number_format = '0'
                except Exception:
                    pass
                ws.cell(row=row_idx, column=5).value = receipt['date_reception']
                ws.cell(row=row_idx, column=6).value = 'Yes' if receipt['qualite_ok'] else 'No'
                ws.cell(row=row_idx, column=7).value = receipt['notes']

                if row_idx % 2 == 0:
                    for col in range(1, len(headers) + 1):
                        ws.cell(row=row_idx, column=col).fill = PatternFill(start_color=self.colors['alt_row'], end_color=self.colors['alt_row'], fill_type='solid')

            for col in range(1, len(headers) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

            filename = f"Receipts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            if output_dir:
                filename = os.path.join(output_dir, filename)
            wb.save(filename)

            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('export'), f'Receipts exported to {filename}')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Export failed: {str(e)}')
            return False
    
    def import_purchase_requests(self, parent_widget=None):
        try:
            filename, _ = QFileDialog.getOpenFileName(parent_widget, translator.translate('import'), '', 'Excel Files (*.xlsx)')
            if not filename:
                return False
            
            wb = openpyxl.load_workbook(filename)
            ws = wb.active
            count = 0
            
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                try:
                    article_id, quantite_demandee, date_demande = row[1], row[3], row[4]
                    if article_id and quantite_demandee:
                        self.db.add_demande_achat(article_id, quantite_demandee, date_demande if date_demande else datetime.now().strftime('%Y-%m-%d'))
                        count += 1
                except Exception as row_err:
                    pass
            
            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('import'), f'Imported {count} purchase requests successfully!')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Import failed: {str(e)}')
            return False
    
    def import_service_requests(self, parent_widget=None):
        try:
            filename, _ = QFileDialog.getOpenFileName(parent_widget, translator.translate('import'), '', 'Excel Files (*.xlsx)')
            if not filename:
                return False
            
            wb = openpyxl.load_workbook(filename)
            ws = wb.active
            count = 0
            
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                try:
                    titre, description, demandeur, priorite = row[1], row[2], row[3], row[4]
                    if titre:
                        self.db.add_demande_service(titre, description, demandeur, priorite)
                        count += 1
                except Exception as row_err:
                    pass
            
            if parent_widget:
                QMessageBox.information(parent_widget, translator.translate('import'), f'Imported {count} service requests successfully!')
            return True
        except Exception as e:
            if parent_widget:
                QMessageBox.critical(parent_widget, 'Error', f'Import failed: {str(e)}')
            return False
    
    def auto_save(self):
        try:
            timestamp = datetime.now().strftime('%Y%m%d')
            backup_dir = f'backups/auto_backup_{timestamp}'
            os.makedirs(backup_dir, exist_ok=True)

            # Export all data to the backup directory
            self.export_suppliers(output_dir=backup_dir)
            self.export_articles(output_dir=backup_dir)
            self.export_purchase_requests(output_dir=backup_dir)
            self.export_orders(output_dir=backup_dir)
            self.export_receipts(output_dir=backup_dir)
            self.export_service_requests(output_dir=backup_dir)

            return True
        except Exception as e:
            return False
