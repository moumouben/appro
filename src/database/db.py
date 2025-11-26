import os
import sqlite3
import hashlib
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, db_path="app_data.db"):
        try:
            # Always store data in user's AppData folder for write permissions
            appdata = os.getenv('APPDATA')
            if appdata:
                app_data_dir = Path(appdata) / 'ETUSAT_APPROVISIONNEMENT'
            else:
                # Fallback for non-Windows systems
                app_data_dir = Path.home() / '.ETUSAT_APPROVISIONNEMENT'
            
            # Create directory with full permissions
            app_data_dir.mkdir(parents=True, exist_ok=True)
            
            # Always use AppData directory, never Program Files
            self.db_path = str(app_data_dir / "app_data.db")
                
            self.init_database()
        except Exception as e:
            raise Exception(f"Database initialization failed: {str(e)}")
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fournisseurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL UNIQUE,
                adresse TEXT,
                telephone TEXT,
                email TEXT,
                contact_person TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actif INTEGER DEFAULT 1
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL UNIQUE,
                code TEXT NOT NULL UNIQUE,
                unite TEXT DEFAULT 'Pièce',
                stock_actuel INTEGER DEFAULT 0,
                stock_min INTEGER DEFAULT 10,
                stock_max INTEGER DEFAULT 100,
                prix_unitaire REAL DEFAULT 0.0,
                fournisseur_id INTEGER,
                description TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actif INTEGER DEFAULT 1,
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS demandes_achat (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                quantite INTEGER NOT NULL,
                demandeur TEXT,
                date_demande TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                statut TEXT DEFAULT 'En attente',
                notes TEXT,
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bons_commande (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fournisseur_id INTEGER NOT NULL,
                date_commande TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_livraison_prevue TIMESTAMP,
                total REAL DEFAULT 0.0,
                statut TEXT DEFAULT 'Brouillon',
                notes TEXT,
                devise TEXT DEFAULT 'DZD',
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS details_bons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bon_commande_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL,
                quantite INTEGER NOT NULL,
                prix_unitaire REAL DEFAULT 0.0,
                total REAL DEFAULT 0.0,
                FOREIGN KEY(bon_commande_id) REFERENCES bons_commande(id),
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS receptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bon_commande_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL,
                quantite_reçue INTEGER NOT NULL,
                date_reception TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                qualite_ok INTEGER DEFAULT 1,
                notes TEXT,
                FOREIGN KEY(bon_commande_id) REFERENCES bons_commande(id),
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mouvement_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                type_mouvement TEXT,
                quantite INTEGER NOT NULL,
                date_mouvement TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reference TEXT,
                notes TEXT,
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS demandes_service (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL,
                description TEXT,
                demandeur TEXT,
                date_demande TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_resolution TIMESTAMP,
                statut TEXT DEFAULT 'En attente',
                priorite TEXT DEFAULT 'Normale',
                notes TEXT,
                FOREIGN KEY(demandeur) REFERENCES fournisseurs(nom)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                full_name TEXT,
                role TEXT DEFAULT 'user',
                email TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actif INTEGER DEFAULT 1
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT,
                related_type TEXT,
                related_id INTEGER,
                file_name TEXT NOT NULL,
                storage_path TEXT NOT NULL,
                mime_type TEXT,
                file_size INTEGER,
                ocr_text TEXT,
                scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scanned_by INTEGER,
                keywords TEXT,
                checksum TEXT,
                secure INTEGER DEFAULT 0,
                deleted INTEGER DEFAULT 0,
                FOREIGN KEY(scanned_by) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_facture TEXT NOT NULL UNIQUE,
                fournisseur_id INTEGER NOT NULL,
                date_facture TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_echeance TIMESTAMP,
                montant_total REAL NOT NULL,
                devise TEXT DEFAULT 'DZD',
                description TEXT,
                statut TEXT DEFAULT 'Reçue',
                po_id INTEGER,
                bon_livraison_id INTEGER,
                date_reception TIMESTAMP,
                recu_par INTEGER,
                notes TEXT,
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id),
                FOREIGN KEY(po_id) REFERENCES bons_commande(id),
                FOREIGN KEY(recu_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS details_factures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                facture_id INTEGER NOT NULL,
                article_id INTEGER,
                description TEXT,
                quantite INTEGER,
                prix_unitaire REAL,
                montant REAL,
                FOREIGN KEY(facture_id) REFERENCES invoices(id),
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoice_matching (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                facture_id INTEGER NOT NULL UNIQUE,
                po_id INTEGER,
                grn_id INTEGER,
                po_amount REAL,
                grn_amount REAL,
                invoice_amount REAL,
                statut_matching TEXT DEFAULT 'En attente',
                ecart_po REAL,
                ecart_grn REAL,
                date_matching TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                matched_by INTEGER,
                notes TEXT,
                FOREIGN KEY(facture_id) REFERENCES invoices(id),
                FOREIGN KEY(po_id) REFERENCES bons_commande(id),
                FOREIGN KEY(grn_id) REFERENCES receptions(id),
                FOREIGN KEY(matched_by) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                facture_id INTEGER NOT NULL,
                montant_paye REAL NOT NULL,
                mode_paiement TEXT,
                date_paiement TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reference_paiement TEXT,
                statut TEXT DEFAULT 'Planifié',
                approuve_par INTEGER,
                date_approbation TIMESTAMP,
                numero_cheque TEXT,
                numero_virement TEXT,
                notes TEXT,
                FOREIGN KEY(facture_id) REFERENCES invoices(id),
                FOREIGN KEY(approuve_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS approval_workflow (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                facture_id INTEGER NOT NULL,
                approver_id INTEGER NOT NULL,
                niveau INTEGER,
                statut TEXT DEFAULT 'En attente',
                commentaire TEXT,
                date_approbation TIMESTAMP,
                montant_limite REAL,
                FOREIGN KEY(facture_id) REFERENCES invoices(id),
                FOREIGN KEY(approver_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rfq (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_rfq TEXT NOT NULL UNIQUE,
                titre TEXT NOT NULL,
                description TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_echeance TIMESTAMP,
                creee_par INTEGER,
                statut TEXT DEFAULT 'Brouillon',
                montant_budget REAL,
                notes TEXT,
                FOREIGN KEY(creee_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rfq_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfq_id INTEGER NOT NULL,
                article_id INTEGER,
                description TEXT,
                quantite INTEGER,
                unite TEXT,
                specifications TEXT,
                FOREIGN KEY(rfq_id) REFERENCES rfq(id),
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rfq_invitations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfq_id INTEGER NOT NULL,
                fournisseur_id INTEGER NOT NULL,
                date_invitation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_echeance TIMESTAMP,
                statut TEXT DEFAULT 'Invité',
                notes TEXT,
                FOREIGN KEY(rfq_id) REFERENCES rfq(id),
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quotations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_quotation TEXT NOT NULL UNIQUE,
                rfq_id INTEGER,
                fournisseur_id INTEGER NOT NULL,
                date_quotation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_validite TIMESTAMP,
                montant_total REAL,
                devise TEXT DEFAULT 'DZD',
                delai_livraison INTEGER,
                conditions_paiement TEXT,
                statut TEXT DEFAULT 'Reçue',
                notes TEXT,
                evaluee_par INTEGER,
                FOREIGN KEY(rfq_id) REFERENCES rfq(id),
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id),
                FOREIGN KEY(evaluee_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quotation_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quotation_id INTEGER NOT NULL,
                item_numero INTEGER,
                description TEXT,
                quantite INTEGER,
                prix_unitaire REAL,
                montant REAL,
                FOREIGN KEY(quotation_id) REFERENCES quotations(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quotation_evaluation (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfq_id INTEGER NOT NULL,
                quotation_id INTEGER NOT NULL,
                score_prix REAL,
                score_qualite REAL,
                score_delai REAL,
                score_conditions REAL,
                score_total REAL,
                classement INTEGER,
                commentaire TEXT,
                evaluate_par INTEGER,
                date_evaluation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(rfq_id) REFERENCES rfq(id),
                FOREIGN KEY(quotation_id) REFERENCES quotations(id),
                FOREIGN KEY(evaluate_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS equipements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_equip TEXT NOT NULL UNIQUE,
                nom TEXT NOT NULL,
                type_equip TEXT,
                description TEXT,
                marque TEXT,
                modele TEXT,
                numero_serie TEXT,
                date_acquisition TIMESTAMP,
                valeur_achat REAL,
                localisation TEXT,
                statut TEXT DEFAULT 'En service',
                date_mise_en_service TIMESTAMP,
                date_derniere_maintenance TIMESTAMP,
                responsable_id INTEGER,
                notes TEXT,
                FOREIGN KEY(responsable_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS piece_rechange (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_piece TEXT NOT NULL UNIQUE,
                nom TEXT NOT NULL,
                article_id INTEGER,
                description TEXT,
                quantite_stock INTEGER DEFAULT 0,
                quantite_min INTEGER DEFAULT 5,
                quantite_max INTEGER DEFAULT 50,
                pour_equipement_id INTEGER,
                fournisseur_id INTEGER,
                prix_unitaire REAL,
                date_derniere_commande TIMESTAMP,
                notes TEXT,
                FOREIGN KEY(article_id) REFERENCES articles(id),
                FOREIGN KEY(pour_equipement_id) REFERENCES equipements(id),
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS boites_outillage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_boite TEXT NOT NULL UNIQUE,
                nom TEXT NOT NULL,
                description TEXT,
                localisation TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                responsable_id INTEGER,
                statut TEXT DEFAULT 'Disponible',
                contenu_description TEXT,
                FOREIGN KEY(responsable_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pieces_boite (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                boite_id INTEGER NOT NULL,
                piece_id INTEGER NOT NULL,
                quantite INTEGER DEFAULT 1,
                FOREIGN KEY(boite_id) REFERENCES boites_outillage(id),
                FOREIGN KEY(piece_id) REFERENCES piece_rechange(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS maintenance_equip (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                equipement_id INTEGER NOT NULL,
                date_maintenance TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                type_maintenance TEXT,
                description TEXT,
                cout_maintenance REAL,
                effectuee_par INTEGER,
                prochaine_maintenance TIMESTAMP,
                notes TEXT,
                FOREIGN KEY(equipement_id) REFERENCES equipements(id),
                FOREIGN KEY(effectuee_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS consommation_pieces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                piece_id INTEGER NOT NULL,
                quantite_consommee INTEGER,
                date_consommation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                utilisee_par INTEGER,
                equipement_id INTEGER,
                motif TEXT,
                bon_reference TEXT,
                FOREIGN KEY(piece_id) REFERENCES piece_rechange(id),
                FOREIGN KEY(utilisee_par) REFERENCES users(id),
                FOREIGN KEY(equipement_id) REFERENCES equipements(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                username TEXT,
                action TEXT NOT NULL,
                module TEXT,
                entity_type TEXT,
                entity_id INTEGER,
                entity_name TEXT,
                operation TEXT,
                old_values TEXT,
                new_values TEXT,
                status TEXT,
                ip_address TEXT,
                notes TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_changes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                audit_log_id INTEGER NOT NULL,
                field_name TEXT,
                old_value TEXT,
                new_value TEXT,
                FOREIGN KEY(audit_log_id) REFERENCES audit_logs(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                message TEXT,
                notification_type TEXT,
                related_entity_type TEXT,
                related_entity_id INTEGER,
                priority TEXT DEFAULT 'Normal',
                read_status INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                read_at TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notification_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                notification_type TEXT,
                send_email INTEGER DEFAULT 1,
                send_in_app INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_parc TEXT NOT NULL UNIQUE,
                immatriculation TEXT NOT NULL UNIQUE,
                marque TEXT,
                modele TEXT,
                annee INTEGER,
                type_vehicule TEXT DEFAULT 'Bus',
                capacite_passagers INTEGER,
                numero_chassis TEXT,
                numero_moteur TEXT,
                date_acquisition TIMESTAMP,
                valeur_acquisition REAL,
                kilometrage_actuel INTEGER DEFAULT 0,
                statut TEXT DEFAULT 'En service',
                couleur TEXT,
                carburant_type TEXT DEFAULT 'Diesel',
                capacite_reservoir REAL,
                consommation_moyenne REAL,
                date_derniere_revision TIMESTAMP,
                prochain_controle_technique TIMESTAMP,
                assurance_numero TEXT,
                assurance_echeance TIMESTAMP,
                km_dernier_vidange INTEGER DEFAULT 0,
                intervalle_vidange INTEGER DEFAULT 10000,
                date_dernier_vidange TIMESTAMP,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actif INTEGER DEFAULT 1,
                notes TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS carburant (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicule_id INTEGER NOT NULL,
                date_ravitaillement TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                quantite_litres REAL NOT NULL,
                prix_unitaire REAL,
                montant_total REAL,
                kilometrage INTEGER,
                type_carburant TEXT DEFAULT 'Diesel',
                station_service TEXT,
                bon_reference TEXT,
                plein INTEGER DEFAULT 0,
                effectue_par INTEGER,
                consommation_calculee REAL,
                notes TEXT,
                FOREIGN KEY(vehicule_id) REFERENCES vehicules(id),
                FOREIGN KEY(effectue_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS maintenances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicule_id INTEGER NOT NULL,
                date_maintenance TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                kilometrage INTEGER,
                type_maintenance TEXT NOT NULL,
                description TEXT,
                cout_main_oeuvre REAL DEFAULT 0,
                cout_pieces REAL DEFAULT 0,
                cout_total REAL DEFAULT 0,
                duree_heures REAL,
                atelier TEXT,
                technicien TEXT,
                statut TEXT DEFAULT 'Planifiée',
                priorite TEXT DEFAULT 'Normale',
                date_planifiee TIMESTAMP,
                date_debut TIMESTAMP,
                date_fin TIMESTAMP,
                prochain_entretien_km INTEGER,
                prochain_entretien_date TIMESTAMP,
                bon_travail TEXT,
                effectue_par INTEGER,
                notes TEXT,
                FOREIGN KEY(vehicule_id) REFERENCES vehicules(id),
                FOREIGN KEY(effectue_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS maintenance_pieces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                maintenance_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL,
                piece_numero TEXT,
                quantite INTEGER DEFAULT 1,
                prix_unitaire REAL,
                montant REAL,
                reference_fournisseur TEXT,
                FOREIGN KEY(maintenance_id) REFERENCES maintenances(id),
                FOREIGN KEY(article_id) REFERENCES articles(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pneumatiques (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_pneu TEXT NOT NULL UNIQUE,
                marque TEXT,
                modele TEXT,
                dimension TEXT NOT NULL,
                type_pneu TEXT DEFAULT 'Standard',
                dot TEXT,
                date_achat TIMESTAMP,
                prix_achat REAL,
                kilometrage_pose INTEGER DEFAULT 0,
                profondeur_sculpture REAL,
                pression_recommandee REAL,
                statut TEXT DEFAULT 'Stock',
                localisation TEXT,
                fournisseur_id INTEGER,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mouvements_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('ENTREE', 'SORTIE')),
                article_id INTEGER NOT NULL,
                quantite INTEGER NOT NULL,
                motif TEXT,
                remarques TEXT,
                demandeur TEXT,
                demande_service_id INTEGER,
                user_id INTEGER,
                fournisseur_id INTEGER,
                fournisseur_nom TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(article_id) REFERENCES articles(id),
                FOREIGN KEY(demande_service_id) REFERENCES demandes_service(id),
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
            )
        ''')
        
        cursor.execute("PRAGMA table_info(mouvements_stock)")
        existing_columns = {row['name'] for row in cursor.fetchall()}
        if 'demandeur' not in existing_columns:
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN demandeur TEXT")
        if 'demande_service_id' not in existing_columns:
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN demande_service_id INTEGER")
        if 'fournisseur_id' not in existing_columns:
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN fournisseur_id INTEGER")
        if 'fournisseur_nom' not in existing_columns:
            cursor.execute("ALTER TABLE mouvements_stock ADD COLUMN fournisseur_nom TEXT")
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS affectation_pneus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pneu_id INTEGER NOT NULL,
                vehicule_id INTEGER NOT NULL,
                position TEXT NOT NULL,
                date_montage TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                kilometrage_montage INTEGER,
                date_demontage TIMESTAMP,
                kilometrage_demontage INTEGER,
                kilometrage_parcouru INTEGER,
                raison_demontage TEXT,
                montage_par INTEGER,
                actif INTEGER DEFAULT 1,
                notes TEXT,
                FOREIGN KEY(pneu_id) REFERENCES pneumatiques(id),
                FOREIGN KEY(vehicule_id) REFERENCES vehicules(id),
                FOREIGN KEY(montage_par) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inspections_pneus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pneu_id INTEGER NOT NULL,
                vehicule_id INTEGER,
                date_inspection TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                kilometrage INTEGER,
                profondeur_sculpture REAL,
                pression REAL,
                etat_general TEXT,
                usure_irreguliere INTEGER DEFAULT 0,
                dommages TEXT,
                action_requise TEXT,
                inspecteur INTEGER,
                notes TEXT,
                FOREIGN KEY(pneu_id) REFERENCES pneumatiques(id),
                FOREIGN KEY(vehicule_id) REFERENCES vehicules(id),
                FOREIGN KEY(inspecteur) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historique_vehicules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicule_id INTEGER NOT NULL,
                date_evenement TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                type_evenement TEXT NOT NULL,
                description TEXT,
                kilometrage INTEGER,
                cout REAL,
                document_reference TEXT,
                enregistre_par INTEGER,
                notes TEXT,
                FOREIGN KEY(vehicule_id) REFERENCES vehicules(id),
                FOREIGN KEY(enregistre_par) REFERENCES users(id)
            )
        ''')
        
        # Always ensure admin user exists
        cursor.execute('SELECT COUNT(*) as count FROM users WHERE username = ?', ('admin',))
        admin_count = cursor.fetchone()['count']
        
        if admin_count == 0:
            admin_password = self.hash_password('admin123')
            cursor.execute('''
                INSERT OR REPLACE INTO users (username, password, full_name, role, email, actif)
                VALUES (?, ?, ?, ?, ?, 1)
            ''', ('admin', admin_password, 'Administrator', 'admin', 'admin@app.local'))
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM users WHERE username = ? AND actif = 1', (username,))
            user = cursor.fetchone()
            
            if user:
                hashed_password = self.hash_password(password)
                if user['password'] == hashed_password:
                    return {'id': user['id'], 'username': user['username'], 'full_name': user['full_name'], 'role': user['role']}
            
            return None
        except Exception as e:
            return None
        finally:
            conn.close()
    
    def get_user(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            return cursor.fetchone()
        except Exception:
            return None
        finally:
            conn.close()
    
    def get_all_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT id, username, full_name, role, email, date_created, actif FROM users ORDER BY date_created DESC')
            return cursor.fetchall()
        except Exception:
            return []
        finally:
            conn.close()
    
    def change_password(self, username, old_password, new_password):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()
            
            if not user:
                return False, 'المستخدم غير موجود'
            
            if user['password'] != self.hash_password(old_password):
                return False, 'كلمة السر القديمة غير صحيحة'
            
            new_hashed = self.hash_password(new_password)
            cursor.execute('UPDATE users SET password = ? WHERE username = ?', (new_hashed, username))
            conn.commit()
            return True, 'تم تغيير كلمة السر بنجاح'
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()
    
    def add_user(self, username, password, full_name, role, email):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            hashed_password = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password, full_name, role, email, actif)
                VALUES (?, ?, ?, ?, ?, 1)
            ''', (username, hashed_password, full_name, role, email))
            conn.commit()
            return True, 'تم إنشاء المستخدم بنجاح'
        except sqlite3.IntegrityError:
            return False, 'اسم المستخدم موجود بالفعل'
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()
    
    def delete_user(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE users SET actif = 0 WHERE id = ?', (user_id,))
            conn.commit()
            return True, 'تم حذف المستخدم بنجاح'
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()
    
    def reset_user_password(self, user_id, new_password):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            hashed_password = self.hash_password(new_password)
            cursor.execute('UPDATE users SET password = ? WHERE id = ?', (hashed_password, user_id))
            conn.commit()
            return True, 'تم إعادة تعيين كلمة السر بنجاح'
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()
    
    def add_fournisseur(self, nom, adresse, telephone, email, contact_person):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO fournisseurs (nom, adresse, telephone, email, contact_person)
                VALUES (?, ?, ?, ?, ?)
            ''', (nom, adresse, telephone, email, contact_person))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_fournisseurs(self, actif_only=True):
        conn = self.get_connection()
        cursor = conn.cursor()
        if actif_only:
            cursor.execute('SELECT * FROM fournisseurs WHERE actif = 1 ORDER BY nom')
        else:
            cursor.execute('SELECT * FROM fournisseurs ORDER BY nom')
        return cursor.fetchall()
    
    def update_supplier(self, supplier_id, nom, adresse, telephone, email, contact_person):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE fournisseurs 
                SET nom = ?, adresse = ?, telephone = ?, email = ?, contact_person = ?
                WHERE id = ?
            ''', (nom, adresse, telephone, email, contact_person, supplier_id))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def delete_supplier(self, supplier_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM fournisseurs WHERE id = ?', (supplier_id,))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def add_article(self, nom, code, unite, stock_min, stock_max, prix_unitaire, fournisseur_id, description):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            # التحقق من وجود الكود أو الاسم
            cursor.execute('SELECT id FROM articles WHERE (code = ? OR nom = ?) AND actif = 1', (code, nom))
            existing = cursor.fetchone()
            if existing:
                return None  # العنصر موجود
            
            cursor.execute('''
                INSERT INTO articles (nom, code, unite, stock_min, stock_max, prix_unitaire, fournisseur_id, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (nom, code, unite, stock_min, stock_max, prix_unitaire, fournisseur_id, description))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            print(f"IntegrityError: {e}")
            return None
        except Exception as e:
            print(f"Error adding article: {e}")
            return None
        finally:
            conn.close()
    
    def get_articles(self, actif_only=True):
        conn = self.get_connection()
        cursor = conn.cursor()
        if actif_only:
            cursor.execute('''
                SELECT a.*, f.nom as fournisseur_nom 
                FROM articles a
                LEFT JOIN fournisseurs f ON a.fournisseur_id = f.id
                WHERE a.actif = 1
                ORDER BY a.nom
            ''')
        else:
            cursor.execute('''
                SELECT a.*, f.nom as fournisseur_nom 
                FROM articles a
                LEFT JOIN fournisseurs f ON a.fournisseur_id = f.id
                ORDER BY a.nom
            ''')
        return cursor.fetchall()
    
    def update_stock(self, article_id, nouvelle_quantite):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE articles SET stock_actuel = ? WHERE id = ?', (nouvelle_quantite, article_id))
        conn.commit()
        conn.close()
    
    def get_low_stock_items(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.*, f.nom as fournisseur_nom
            FROM articles a
            LEFT JOIN fournisseurs f ON a.fournisseur_id = f.id
            WHERE a.stock_actuel <= a.stock_min AND a.actif = 1
            ORDER BY a.stock_actuel
        ''')
        items = cursor.fetchall()
        conn.close()
        return items
    
    def add_bon_commande(self, fournisseur_id, details, date_livraison_prevue, notes):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO bons_commande (fournisseur_id, date_livraison_prevue, notes, statut)
                VALUES (?, ?, ?, 'Brouillon')
            ''', (fournisseur_id, date_livraison_prevue, notes))
            bon_id = cursor.lastrowid
            
            total = 0
            for detail in details:
                article_id, quantite, prix_unitaire = detail
                ligne_total = quantite * prix_unitaire
                total += ligne_total
                cursor.execute('''
                    INSERT INTO details_bons (bon_commande_id, article_id, quantite, prix_unitaire, total)
                    VALUES (?, ?, ?, ?, ?)
                ''', (bon_id, article_id, quantite, prix_unitaire, ligne_total))
            
            cursor.execute('UPDATE bons_commande SET total = ? WHERE id = ?', (total, bon_id))
            conn.commit()
            return bon_id
        finally:
            conn.close()
    
    def get_bons_commande(self, statut=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        if statut:
            cursor.execute('''
                SELECT b.*, f.nom as fournisseur_nom
                FROM bons_commande b
                JOIN fournisseurs f ON b.fournisseur_id = f.id
                WHERE b.statut = ?
                ORDER BY b.date_commande DESC
            ''', (statut,))
        else:
            cursor.execute('''
                SELECT b.*, f.nom as fournisseur_nom
                FROM bons_commande b
                JOIN fournisseurs f ON b.fournisseur_id = f.id
                ORDER BY b.date_commande DESC
            ''')
        return cursor.fetchall()
    
    def update_article(self, article_id, nom, code, unite, stock_min, stock_max, prix_unitaire, fournisseur_id, description):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            # التحقق من عدم وجود عنصر آخر بنفس الكود أو الاسم
            cursor.execute('SELECT id FROM articles WHERE (code = ? OR nom = ?) AND id != ? AND actif = 1', (code, nom, article_id))
            existing = cursor.fetchone()
            if existing:
                return False  # يوجد عنصر آخر بنفس البيانات
            
            cursor.execute('''
                UPDATE articles
                SET nom = ?, code = ?, unite = ?, stock_min = ?, stock_max = ?, prix_unitaire = ?, fournisseur_id = ?, description = ?
                WHERE id = ?
            ''', (nom, code, unite, stock_min, stock_max, prix_unitaire, fournisseur_id, description, article_id))
            conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            print(f"IntegrityError: {e}")
            return False
        except Exception as e:
            print(f"Error updating article: {e}")
            return False
        finally:
            conn.close()

    def delete_article(self, article_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE articles SET actif = 0 WHERE id = ?', (article_id,))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    def add_mouvement_stock(self, article_id, type_mouvement, quantite, reference, notes):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO mouvement_stock (article_id, type_mouvement, quantite, reference, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (article_id, type_mouvement, quantite, reference, notes))
        conn.commit()
        conn.close()
    
    def delete_bon_commande(self, bon_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM details_bons WHERE bon_commande_id = ?', (bon_id,))
            cursor.execute('DELETE FROM bons_commande WHERE id = ?', (bon_id,))
            conn.commit()
        finally:
            conn.close()
    
    def update_bon_commande_status(self, bon_id, statut, notes=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            if notes:
                cursor.execute('UPDATE bons_commande SET statut = ?, notes = ? WHERE id = ?',
                               (statut, notes, bon_id))
            else:
                cursor.execute('UPDATE bons_commande SET statut = ? WHERE id = ?',
                               (statut, bon_id))
            conn.commit()
        finally:
            conn.close()

    def add_document(self, reference, related_type, related_id, file_name, storage_path, mime_type, file_size, ocr_text, scanned_by, keywords, checksum, secure):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO documents (reference, related_type, related_id, file_name, storage_path, mime_type, file_size, ocr_text, scanned_by, keywords, checksum, secure)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (reference, related_type, related_id, file_name, storage_path, mime_type, file_size, ocr_text, scanned_by, keywords, checksum, secure))
            conn.commit()
            return cursor.lastrowid
        except Exception:
            return None
        finally:
            conn.close()

    def get_documents(self, related_type=None, related_id=None, include_deleted=False):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            query = 'SELECT * FROM documents'
            filters = []
            params = []
            if related_type:
                filters.append('related_type = ?')
                params.append(related_type)
            if related_id is not None:
                filters.append('related_id = ?')
                params.append(related_id)
            if not include_deleted:
                filters.append('deleted = 0')
            if filters:
                query += ' WHERE ' + ' AND '.join(filters)
            query += ' ORDER BY scan_date DESC'
            cursor.execute(query, tuple(params))
            return cursor.fetchall()
        except Exception:
            return []
        finally:
            conn.close()

    def get_document(self, document_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM documents WHERE id = ?', (document_id,))
            return cursor.fetchone()
        except Exception:
            return None
        finally:
            conn.close()

    def update_document_metadata(self, document_id, reference, keywords, secure):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE documents
                SET reference = ?, keywords = ?, secure = ?
                WHERE id = ?
            ''', (reference, keywords, secure, document_id))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    def soft_delete_document(self, document_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE documents SET deleted = 1 WHERE id = ?', (document_id,))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
