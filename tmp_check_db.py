from src.database.db import Database

db = Database()
print('DB path:', db.db_path)
articles = db.get_articles(actif_only=False)
print('Count:', len(articles))
for a in articles:
    print(a['id'], a['code'], a['nom'], a['stock_actuel'], a['prix_unitaire'], a['fournisseur_nom'], 'actif=' + str(a['actif']))
