from datetime import datetime, timedelta


class EquipmentService:
    def __init__(self, db):
        self.db = db

    def add_equipment(self, numero_equip, nom, type_equip, marque, modele,
                     numero_serie, valeur_achat, localisation, responsible_id, notes=''):
        """إضافة معدة جديدة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO equipements 
                (numero_equip, nom, type_equip, marque, modele, numero_serie,
                 valeur_achat, localisation, date_mise_en_service, 
                 responsable_id, notes, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (numero_equip, nom, type_equip, marque, modele, numero_serie,
                  valeur_achat, localisation, datetime.now().strftime('%Y-%m-%d'),
                  responsible_id, notes, 'En service'))
            
            conn.commit()
            equip_id = cursor.lastrowid
            conn.close()
            
            return True, equip_id, 'تم إضافة المعدة بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def get_equipment_list(self, filters=None):
        """الحصول على قائمة المعدات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT e.*, u.full_name as responsable_nom
                FROM equipements e
                LEFT JOIN users u ON e.responsable_id = u.id
                WHERE 1=1
            '''
            
            params = []
            
            if filters:
                if filters.get('statut'):
                    query += ' AND e.statut = ?'
                    params.append(filters['statut'])
                
                if filters.get('type_equip'):
                    query += ' AND e.type_equip = ?'
                    params.append(filters['type_equip'])
            
            query += ' ORDER BY e.numero_equip'
            
            cursor.execute(query, params)
            equipments = cursor.fetchall()
            conn.close()
            
            return list(equipments) if equipments else []
        
        except Exception:
            return []

    def add_spare_part(self, numero_piece, nom, description, quantite_min,
                      pour_equipement_id, fournisseur_id, prix_unitaire):
        """إضافة قطعة غيار"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO piece_rechange 
                (numero_piece, nom, description, quantite_min, quantite_stock,
                 pour_equipement_id, fournisseur_id, prix_unitaire)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (numero_piece, nom, description, quantite_min, 0,
                  pour_equipement_id, fournisseur_id, prix_unitaire))
            
            conn.commit()
            piece_id = cursor.lastrowid
            conn.close()
            
            return True, piece_id, 'تم إضافة قطعة الغيار بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def get_spare_parts(self, equipment_id=None):
        """الحصول على قطع الغيار"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT p.*, f.nom as fournisseur_nom, e.nom as equip_nom
                FROM piece_rechange p
                LEFT JOIN fournisseurs f ON p.fournisseur_id = f.id
                LEFT JOIN equipements e ON p.pour_equipement_id = e.id
                WHERE 1=1
            '''
            
            params = []
            
            if equipment_id:
                query += ' AND p.pour_equipement_id = ?'
                params.append(equipment_id)
            
            query += ' ORDER BY p.numero_piece'
            
            cursor.execute(query, params)
            parts = cursor.fetchall()
            conn.close()
            
            return list(parts) if parts else []
        
        except Exception:
            return []

    def get_low_stock_parts(self):
        """الحصول على قطع الغيار منخفضة المخزون"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT p.*, f.nom as fournisseur_nom
                FROM piece_rechange p
                LEFT JOIN fournisseurs f ON p.fournisseur_id = f.id
                WHERE p.quantite_stock <= p.quantite_min
                ORDER BY p.quantite_stock ASC
            ''')
            
            parts = cursor.fetchall()
            conn.close()
            
            return list(parts) if parts else []
        
        except Exception:
            return []

    def consume_spare_part(self, piece_id, quantite, utilisee_par, equipment_id=None, motif=''):
        """تسجيل استهلاك قطعة غيار"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT quantite_stock FROM piece_rechange WHERE id = ?', (piece_id,))
            result = cursor.fetchone()
            
            if not result or result['quantite_stock'] < quantite:
                conn.close()
                return False, 'المخزون غير كافي'
            
            cursor.execute('''
                INSERT INTO consommation_pieces 
                (piece_id, quantite_consommee, utilisee_par, equipement_id, motif)
                VALUES (?, ?, ?, ?, ?)
            ''', (piece_id, quantite, utilisee_par, equipment_id, motif))
            
            cursor.execute('''
                UPDATE piece_rechange 
                SET quantite_stock = quantite_stock - ?
                WHERE id = ?
            ''', (quantite, piece_id))
            
            conn.commit()
            conn.close()
            
            return True, 'تم تسجيل الاستهلاك بنجاح'
        
        except Exception as e:
            return False, str(e)

    def add_toolbox(self, numero_boite, nom, description, localisation, responsible_id):
        """إضافة صندوق أدوات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO boites_outillage 
                (numero_boite, nom, description, localisation, responsable_id, statut)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (numero_boite, nom, description, localisation, responsible_id, 'Disponible'))
            
            conn.commit()
            boite_id = cursor.lastrowid
            conn.close()
            
            return True, boite_id, 'تم إضافة صندوق الأدوات بنجاح'
        
        except Exception as e:
            return False, None, str(e)

    def add_part_to_toolbox(self, boite_id, piece_id, quantite):
        """إضافة قطعة غيار إلى صندوق أدوات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO pieces_boite (boite_id, piece_id, quantite)
                VALUES (?, ?, ?)
            ''', (boite_id, piece_id, quantite))
            
            conn.commit()
            conn.close()
            
            return True, 'تم إضافة القطعة للصندوق بنجاح'
        
        except Exception as e:
            return False, str(e)

    def record_maintenance(self, equipement_id, type_maintenance, description,
                          cout_maintenance, effectuee_par, jours_prochaine=90):
        """تسجيل صيانة معدة"""
        try:
            prochaine_maintenance = datetime.now() + timedelta(days=jours_prochaine)
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO maintenance_equip 
                (equipement_id, type_maintenance, description, cout_maintenance,
                 effectuee_par, prochaine_maintenance)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (equipement_id, type_maintenance, description, cout_maintenance,
                  effectuee_par, prochaine_maintenance.strftime('%Y-%m-%d')))
            
            cursor.execute('''
                UPDATE equipements 
                SET date_derniere_maintenance = ?
                WHERE id = ?
            ''', (datetime.now().strftime('%Y-%m-%d'), equipement_id))
            
            conn.commit()
            conn.close()
            
            return True, 'تم تسجيل الصيانة بنجاح'
        
        except Exception as e:
            return False, str(e)

    def get_maintenance_history(self, equipement_id):
        """الحصول على سجل الصيانة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT m.*, u.full_name as effectuee_par_nom
                FROM maintenance_equip m
                LEFT JOIN users u ON m.effectuee_par = u.id
                WHERE m.equipement_id = ?
                ORDER BY m.date_maintenance DESC
            ''', (equipement_id,))
            
            history = cursor.fetchall()
            conn.close()
            
            return list(history) if history else []
        
        except Exception:
            return []

    def get_due_maintenance(self):
        """الحصول على المعدات المستحقة للصيانة"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT m.*, e.nom as equip_nom, e.numero_equip
                FROM maintenance_equip m
                JOIN equipements e ON m.equipement_id = e.id
                WHERE m.prochaine_maintenance <= date('now')
                AND m.prochaine_maintenance > date('now', '-30 days')
                ORDER BY m.prochaine_maintenance ASC
            ''')
            
            due_items = cursor.fetchall()
            conn.close()
            
            return list(due_items) if due_items else []
        
        except Exception:
            return []

    def get_equipment_statistics(self):
        """إحصائيات المعدات"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_equip,
                    SUM(CASE WHEN statut = 'En service' THEN 1 ELSE 0 END) as en_service,
                    SUM(CASE WHEN statut = 'Maintenance' THEN 1 ELSE 0 END) as en_maintenance,
                    SUM(valeur_achat) as valeur_totale
                FROM equipements
            ''')
            
            stats = cursor.fetchone()
            conn.close()
            
            return dict(stats) if stats else {}
        
        except Exception:
            return {}

    def get_consumption_report(self, equipment_id=None, days=30):
        """تقرير استهلاك قطع الغيار"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT 
                    p.numero_piece,
                    p.nom,
                    SUM(c.quantite_consommee) as total_consomme,
                    COUNT(c.id) as nombre_operations,
                    u.full_name as utilisee_par_nom
                FROM consommation_pieces c
                JOIN piece_rechange p ON c.piece_id = p.id
                LEFT JOIN users u ON c.utilisee_par = u.id
                WHERE c.date_consommation >= datetime('now', '-' || ? || ' days')
            '''
            
            params = [days]
            
            if equipment_id:
                query += ' AND c.equipement_id = ?'
                params.append(equipment_id)
            
            query += ' GROUP BY p.id, c.utilisee_par ORDER BY total_consomme DESC'
            
            cursor.execute(query, params)
            report = cursor.fetchall()
            conn.close()
            
            return list(report) if report else []
        
        except Exception:
            return []
