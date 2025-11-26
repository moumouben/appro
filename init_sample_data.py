from src.database.db import Database

def init_sample_data():
    db = Database()
    
    suppliers = [
        ('Fournisseur A', 'Alger', '021234567', 'contact@fournisseura.dz', 'Ahmed'),
        ('Fournisseur B', 'Oran', '041234567', 'contact@fournisseurb.dz', 'Fatima'),
        ('Fournisseur C', 'Constantine', '031234567', 'contact@fournisseurc.dz', 'Mohamed'),
        ('Fournisseur D', 'Blida', '025234567', 'contact@fournisseurd.dz', 'Leila'),
    ]
    
    supplier_ids = []
    for nom, adresse, telephone, email, contact in suppliers:
        sid = db.add_fournisseur(nom, adresse, telephone, email, contact)
        if sid:
            supplier_ids.append(sid)
            print(f"✓ Added supplier: {nom}")
        else:
            print(f"✗ Supplier {nom} already exists")
    
    articles_data = [
        ('ART001', 'Vis M4', 'Pièce', 50, 500, 0.50, supplier_ids[0], 'Vis métallique M4'),
        ('ART002', 'Roulement 6205', 'Pièce', 10, 100, 25.00, supplier_ids[1], 'Roulement à billes'),
        ('ART003', 'Chaîne 10x20', 'Mètre', 20, 200, 5.00, supplier_ids[0], 'Chaîne de transmission'),
        ('ART004', 'Huile moteur 5L', 'Litre', 5, 50, 8.50, supplier_ids[2], 'Huile minérale moteur'),
        ('ART005', 'Filtre à air', 'Pièce', 3, 30, 12.00, supplier_ids[1], 'Filtre moteur'),
        ('ART006', 'Courroie trapézoïdale', 'Pièce', 5, 40, 15.00, supplier_ids[3], 'Courroie moteur'),
        ('ART007', 'Tige filetée M10', 'Mètre', 10, 100, 2.50, supplier_ids[0], 'Tige acier inoxydable'),
        ('ART008', 'Écrou hexagonal', 'Pièce', 100, 1000, 0.30, supplier_ids[2], 'Écrou DIN 934'),
    ]
    
    for code, nom, unite, stock_min, stock_max, prix, fournisseur_id, description in articles_data:
        aid = db.add_article(nom, code, unite, stock_min, stock_max, prix, fournisseur_id, description)
        if aid:
            db.update_stock(aid, stock_min + 10)
            print(f"✓ Added article: {nom} ({code})")
        else:
            print(f"✗ Article {nom} already exists")
    
    print("\n✓ Sample data initialized successfully!")

if __name__ == '__main__':
    init_sample_data()
