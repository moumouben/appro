from datetime import datetime, timedelta


class RFQService:
    def __init__(self, db):
        self.db = db

    def create_rfq(self, numero_rfq, titre, description, montant_budget, created_by, days_validity=15):
        """إنشاء طلب عروض جديد"""
        try:
            date_echeance = datetime.now() + timedelta(days=days_validity)
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO rfq (numero_rfq, titre, description, date_echeance, 
                                creee_par, statut, montant_budget)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (numero_rfq, titre, description, date_echeance.strftime('%Y-%m-%d'),
                  created_by, 'Brouillon', montant_budget))
            
            conn.commit()
            rfq_id = cursor.lastrowid
            conn.close()
            
            return True, rfq_id, 'تم إنشاء طلب العروض بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def add_rfq_item(self, rfq_id, article_id, description, quantite, unite='Pièce', specifications=''):
        """إضافة مادة إلى طلب العروض"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO rfq_items (rfq_id, article_id, description, quantite, unite, specifications)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (rfq_id, article_id, description, quantite, unite, specifications))
            
            conn.commit()
            conn.close()
            
            return True, 'تم إضافة المادة بنجاح'
        
        except Exception as e:
            return False, str(e)

    def invite_suppliers(self, rfq_id, supplier_ids):
        """دعوة موردين للمناقصة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            rfq = self.get_rfq_by_id(rfq_id)
            if not rfq:
                return False, 'طلب العروض غير موجود'
            
            date_echeance = rfq['date_echeance']
            
            for supplier_id in supplier_ids:
                cursor.execute('''
                    INSERT OR IGNORE INTO rfq_invitations 
                    (rfq_id, fournisseur_id, date_echeance, statut)
                    VALUES (?, ?, ?, ?)
                ''', (rfq_id, supplier_id, date_echeance, 'مرسل'))
            
            cursor.execute('UPDATE rfq SET statut = ? WHERE id = ?', ('مرسل', rfq_id))
            conn.commit()
            conn.close()
            
            return True, f'تم دعوة {len(supplier_ids)} موردين'
        
        except Exception as e:
            return False, str(e)

    def receive_quotation(self, rfq_id, fournisseur_id, numero_quotation, montant_total,
                         delai_livraison=30, conditions_paiement='30 jours', notes=''):
        """استقبال عرض سعر من مورد"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            date_validite = datetime.now() + timedelta(days=30)
            
            cursor.execute('''
                INSERT INTO quotations 
                (numero_quotation, rfq_id, fournisseur_id, montant_total, 
                 delai_livraison, conditions_paiement, statut, date_validite, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (numero_quotation, rfq_id, fournisseur_id, montant_total,
                  delai_livraison, conditions_paiement, 'Reçue', date_validite.strftime('%Y-%m-%d'), notes))
            
            quotation_id = cursor.lastrowid
            
            cursor.execute('''
                UPDATE rfq_invitations 
                SET statut = ? 
                WHERE rfq_id = ? AND fournisseur_id = ?
            ''', ('Répondu', rfq_id, fournisseur_id))
            
            conn.commit()
            conn.close()
            
            return True, quotation_id, 'تم استقبال العرض بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def add_quotation_item(self, quotation_id, item_numero, description, quantite, prix_unitaire):
        """إضافة تفصيلة إلى عرض السعر"""
        try:
            montant = quantite * prix_unitaire
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO quotation_items 
                (quotation_id, item_numero, description, quantite, prix_unitaire, montant)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (quotation_id, item_numero, description, quantite, prix_unitaire, montant))
            
            conn.commit()
            conn.close()
            
            return True, 'تم إضافة التفصيلة بنجاح'
        
        except Exception as e:
            return False, str(e)

    def evaluate_quotations(self, rfq_id, evaluator_id):
        """تقييم جميع العروض"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM quotations WHERE rfq_id = ? AND statut = 'Reçue'
                ORDER BY montant_total ASC
            ''', (rfq_id,))
            
            quotations = cursor.fetchall()
            
            if not quotations:
                conn.close()
                return False, 'لا توجد عروض للتقييم'
            
            min_price = quotations[0]['montant_total'] if quotations else 0
            
            for idx, quote in enumerate(quotations, 1):
                score_prix = 100 * (min_price / quote['montant_total']) if quote['montant_total'] > 0 else 0
                score_delai = 100 - (quote['delai_livraison'] - 30) * 2 if quote['delai_livraison'] else 50
                score_delai = max(0, min(100, score_delai))
                
                score_total = (score_prix * 0.5) + (score_delai * 0.5)
                
                cursor.execute('''
                    INSERT INTO quotation_evaluation 
                    (rfq_id, quotation_id, score_prix, score_delai, score_total, 
                     classement, evaluate_par)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (rfq_id, quote['id'], score_prix, score_delai, score_total, idx, evaluator_id))
            
            cursor.execute('UPDATE rfq SET statut = ? WHERE id = ?', ('Évaluée', rfq_id))
            
            conn.commit()
            conn.close()
            
            return True, 'تم تقييم جميع العروض بنجاح'
        
        except Exception as e:
            return False, str(e)

    def award_quotation(self, quotation_id, comments=''):
        """منح العقد لعرض معين"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE quotations SET statut = ? WHERE id = ?
            ''', ('Acceptée', quotation_id))
            
            cursor.execute('SELECT rfq_id FROM quotations WHERE id = ?', (quotation_id,))
            result = cursor.fetchone()
            
            if result:
                cursor.execute('''
                    UPDATE quotations SET statut = ? 
                    WHERE rfq_id = ? AND id != ?
                ''', ('Rejetée', result['rfq_id'], quotation_id))
            
            conn.commit()
            conn.close()
            
            return True, 'تم منح العقد بنجاح'
        
        except Exception as e:
            return False, str(e)

    def get_rfq_by_id(self, rfq_id):
        """الحصول على طلب عروض بالمعرّف"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT r.*, u.full_name as creee_par_nom
                FROM rfq r
                LEFT JOIN users u ON r.creee_par = u.id
                WHERE r.id = ?
            ''', (rfq_id,))
            
            rfq = cursor.fetchone()
            conn.close()
            
            return dict(rfq) if rfq else None
        
        except Exception:
            return None

    def get_rfq_items(self, rfq_id):
        """الحصول على مواد طلب العروض"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT i.*, a.code, a.nom
                FROM rfq_items i
                LEFT JOIN articles a ON i.article_id = a.id
                WHERE i.rfq_id = ?
            ''', (rfq_id,))
            
            items = cursor.fetchall()
            conn.close()
            return [dict(i) for i in items] if items else []
        
        except Exception:
            return []

    def get_rfq_quotations(self, rfq_id):
        """الحصول على العروض المستلمة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT q.*, f.nom as fournisseur_nom
                FROM quotations q
                JOIN fournisseurs f ON q.fournisseur_id = f.id
                WHERE q.rfq_id = ?
                ORDER BY q.montant_total ASC
            ''', (rfq_id,))
            
            quotes = cursor.fetchall()
            conn.close()
            return [dict(q) for q in quotes] if quotes else []
        
        except Exception:
            return []

    def get_all_rfqs(self, filters=None):
        """الحصول على جميع طلبات العروض"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT r.*, 
                       COUNT(DISTINCT q.id) as nombre_quotations,
                       u.full_name
                FROM rfq r
                LEFT JOIN quotations q ON r.id = q.rfq_id
                LEFT JOIN users u ON r.creee_par = u.id
                WHERE 1=1
            '''
            
            params = []
            
            if filters:
                if filters.get('statut'):
                    query += ' AND r.statut = ?'
                    params.append(filters['statut'])
            
            query += ' GROUP BY r.id ORDER BY r.date_creation DESC'
            
            cursor.execute(query, params)
            rfqs = cursor.fetchall()
            conn.close()
            return [dict(r) for r in rfqs] if rfqs else []
        
        except Exception:
            return []

    def get_quotation_comparison_matrix(self, rfq_id):
        """مصفوفة مقارنة العروض"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    q.numero_quotation,
                    f.nom as fournisseur,
                    q.montant_total,
                    q.delai_livraison,
                    q.conditions_paiement,
                    qe.score_total,
                    qe.classement
                FROM quotations q
                LEFT JOIN fournisseurs f ON q.fournisseur_id = f.id
                LEFT JOIN quotation_evaluation qe ON q.id = qe.quotation_id
                WHERE q.rfq_id = ?
                ORDER BY qe.classement ASC, q.montant_total ASC
            ''', (rfq_id,))
            
            data = cursor.fetchall()
            conn.close()
            return [dict(d) for d in data] if data else []
        
        except Exception:
            return []
