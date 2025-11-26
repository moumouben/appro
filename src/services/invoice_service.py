from datetime import datetime, timedelta


class InvoiceService:
    def __init__(self, db):
        self.db = db

    def add_invoice(self, numero_facture, fournisseur_id, date_facture, montant_total, 
                   devise='DZD', description='', notes='', po_id=None):
        """إضافة فاتورة جديدة"""
        try:
            date_echeance = datetime.strptime(date_facture, '%Y-%m-%d') + timedelta(days=30)
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO invoices 
                (numero_facture, fournisseur_id, date_facture, date_echeance, 
                 montant_total, devise, description, statut, po_id, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (numero_facture, fournisseur_id, date_facture, date_echeance.strftime('%Y-%m-%d'),
                  montant_total, devise, description, 'Reçue', po_id, notes))
            
            conn.commit()
            invoice_id = cursor.lastrowid
            conn.close()
            
            return True, invoice_id, 'تم إضافة الفاتورة بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def add_invoice_detail(self, facture_id, article_id, description, quantite, prix_unitaire):
        """إضافة تفاصيل سطر في الفاتورة"""
        try:
            montant = quantite * prix_unitaire
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO details_factures (facture_id, article_id, description, quantite, prix_unitaire, montant)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (facture_id, article_id, description, quantite, prix_unitaire, montant))
            
            conn.commit()
            conn.close()
            
            return True, 'تم إضافة التفصيلة بنجاح'
        
        except Exception as e:
            return False, str(e)

    def get_invoices(self, filters=None):
        """الحصول على قائمة الفواتير"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT i.*, f.nom as fournisseur
                FROM invoices i
                JOIN fournisseurs f ON i.fournisseur_id = f.id
                WHERE 1=1
            '''
            
            params = []
            
            if filters:
                if filters.get('statut'):
                    query += ' AND i.statut = ?'
                    params.append(filters['statut'])
                
                if filters.get('fournisseur_id'):
                    query += ' AND i.fournisseur_id = ?'
                    params.append(filters['fournisseur_id'])
                
                if filters.get('date_start'):
                    query += ' AND i.date_facture >= ?'
                    params.append(filters['date_start'])
                
                if filters.get('date_end'):
                    query += ' AND i.date_facture <= ?'
                    params.append(filters['date_end'])
            
            query += ' ORDER BY i.date_facture DESC'
            
            cursor.execute(query, params)
            invoices = cursor.fetchall()
            conn.close()
            
            return list(invoices) if invoices else []
        
        except Exception:
            return []

    def get_invoice_details(self, facture_id):
        """الحصول على تفاصيل فاتورة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT d.*, a.code, a.nom
                FROM details_factures d
                LEFT JOIN articles a ON d.article_id = a.id
                WHERE d.facture_id = ?
            ''', (facture_id,))
            
            details = cursor.fetchall()
            conn.close()
            
            return list(details) if details else []
        
        except Exception:
            return []

    def three_way_match(self, facture_id, po_id=None, grn_id=None, tolerance=0.05):
        """المطابقة الثلاثية (PO-GRN-Invoice)"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM invoices WHERE id = ?', (facture_id,))
            invoice = cursor.fetchone()
            
            if not invoice:
                return False, 'الفاتورة غير موجودة'
            
            invoice_amount = invoice['montant_total']
            po_amount = None
            grn_amount = None
            statut = 'مطابقة تامة'
            
            if po_id:
                cursor.execute('SELECT SUM(total) as total FROM details_bons WHERE bon_commande_id = ?', (po_id,))
                po_data = cursor.fetchone()
                po_amount = po_data['total'] if po_data else 0
            
            if grn_id:
                cursor.execute('''
                    SELECT SUM(quantite_reçue * (
                        SELECT prix_unitaire FROM articles WHERE id = receptions.article_id
                    )) as total
                    FROM receptions WHERE bon_commande_id = ?
                ''', (grn_id,))
                grn_data = cursor.fetchone()
                grn_amount = grn_data['total'] if grn_data else 0
            
            ecart_po = abs(invoice_amount - po_amount) if po_amount else None
            ecart_grn = abs(invoice_amount - grn_amount) if grn_amount else None
            
            if po_amount and abs(ecart_po) > (invoice_amount * tolerance):
                statut = 'تحذير - اختلاف مع PO'
            
            if grn_amount and abs(ecart_grn) > (invoice_amount * tolerance):
                statut = 'تحذير - اختلاف مع GRN'
            
            cursor.execute('''
                INSERT OR REPLACE INTO invoice_matching 
                (facture_id, po_id, grn_id, po_amount, grn_amount, invoice_amount, 
                 statut_matching, ecart_po, ecart_grn)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (facture_id, po_id, grn_id, po_amount, grn_amount, invoice_amount,
                  statut, ecart_po, ecart_grn))
            
            conn.commit()
            conn.close()
            
            return True, statut
        
        except Exception as e:
            return False, str(e)

    def create_payment(self, facture_id, montant_paye, mode_paiement, reference='', notes=''):
        """إنشاء عملية دفع"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO payments 
                (facture_id, montant_paye, mode_paiement, reference_paiement, statut, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (facture_id, montant_paye, mode_paiement, reference, 'Planifié', notes))
            
            cursor.execute('UPDATE invoices SET statut = ? WHERE id = ?', ('En attente de paiement', facture_id))
            
            conn.commit()
            payment_id = cursor.lastrowid
            conn.close()
            
            return True, payment_id, 'تم إنشاء عملية الدفع بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def approve_payment(self, payment_id, approved_by, commentaire=''):
        """الموافقة على الدفع"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE payments 
                SET statut = ?, approuve_par = ?, date_approbation = datetime('now'), notes = ?
                WHERE id = ?
            ''', ('Approuvé', approved_by, commentaire, payment_id))
            
            conn.commit()
            conn.close()
            
            return True, 'تم الموافقة على الدفع'
        
        except Exception as e:
            return False, str(e)

    def execute_payment(self, payment_id, numero_reference, payment_method_details=''):
        """تنفيذ الدفع"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if payment_method_details.startswith('CHQ'):
                cursor.execute('''
                    UPDATE payments 
                    SET statut = ?, numero_cheque = ?, date_paiement = datetime('now')
                    WHERE id = ?
                ''', ('Payé', numero_reference, payment_id))
            elif payment_method_details.startswith('VIR'):
                cursor.execute('''
                    UPDATE payments 
                    SET statut = ?, numero_virement = ?, date_paiement = datetime('now')
                    WHERE id = ?
                ''', ('Payé', numero_reference, payment_id))
            else:
                cursor.execute('''
                    UPDATE payments 
                    SET statut = ?, reference_paiement = ?, date_paiement = datetime('now')
                    WHERE id = ?
                ''', ('Payé', numero_reference, payment_id))
            
            cursor.execute('SELECT facture_id FROM payments WHERE id = ?', (payment_id,))
            facture_data = cursor.fetchone()
            
            if facture_data:
                cursor.execute('UPDATE invoices SET statut = ? WHERE id = ?', 
                             ('Payée', facture_data['facture_id']))
            
            conn.commit()
            conn.close()
            
            return True, 'تم تنفيذ الدفع بنجاح'
        
        except Exception as e:
            return False, str(e)

    def get_pending_invoices(self):
        """الحصول على الفواتير المعلقة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT i.*, f.nom as fournisseur
                FROM invoices i
                JOIN fournisseurs f ON i.fournisseur_id = f.id
                WHERE i.statut IN ('Reçue', 'En attente de paiement')
                ORDER BY i.date_echeance ASC
            ''')
            
            invoices = cursor.fetchall()
            conn.close()
            
            return list(invoices) if invoices else []
        
        except Exception:
            return []

    def get_overdue_invoices(self):
        """الحصول على الفواتير المتأخرة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT i.*, f.nom as fournisseur,
                       (julianday('now') - julianday(i.date_echeance)) as days_overdue
                FROM invoices i
                JOIN fournisseurs f ON i.fournisseur_id = f.id
                WHERE i.statut IN ('Reçue', 'En attente de paiement')
                AND i.date_echeance < date('now')
                ORDER BY i.date_echeance ASC
            ''')
            
            invoices = cursor.fetchall()
            conn.close()
            
            return list(invoices) if invoices else []
        
        except Exception:
            return []

    def get_supplier_statistics(self):
        """إحصائيات الموردين"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT f.id, f.nom,
                       COUNT(i.id) as nombre_factures,
                       SUM(i.montant_total) as montant_total,
                       AVG(i.montant_total) as montant_moyen
                FROM fournisseurs f
                LEFT JOIN invoices i ON f.id = i.fournisseur_id
                GROUP BY f.id, f.nom
                ORDER BY montant_total DESC
            ''')
            
            stats = cursor.fetchall()
            conn.close()
            
            return list(stats) if stats else []
        
        except Exception:
            return []
