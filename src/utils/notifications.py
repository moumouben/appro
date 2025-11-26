from datetime import datetime
from enum import Enum

class AlertLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class Alert:
    def __init__(self, title, message, level=AlertLevel.INFO, icon="ℹ️", timestamp=None):
        self.title = title
        self.message = message
        self.level = level
        self.icon = icon
        self.timestamp = timestamp or datetime.now()
        self.read = False
    
    def __repr__(self):
        return f"{self.icon} {self.title}: {self.message}"

class NotificationManager:
    def __init__(self, db):
        self.db = db
        self.alerts = []
        self.max_alerts = 50
    
    def add_alert(self, title, message, level=AlertLevel.INFO, icon="ℹ️"):
        alert = Alert(title, message, level, icon)
        self.alerts.insert(0, alert)
        
        if len(self.alerts) > self.max_alerts:
            self.alerts = self.alerts[:self.max_alerts]
        
        return alert
    
    def clear_alerts(self):
        self.alerts = []
    
    def get_unread_count(self):
        return sum(1 for alert in self.alerts if not alert.read)
    
    def mark_all_as_read(self):
        for alert in self.alerts:
            alert.read = True
    
    def check_low_stock(self):
        articles = self.db.get_articles(actif_only=True)
        alerts_added = 0
        
        for article in articles:
            if article['stock_actuel'] <= article['stock_min']:
                title = f"⚠️ Low Stock: {article['nom']}"
                message = f"Current stock: {article['stock_actuel']} (Min: {article['stock_min']})"
                
                existing = any(
                    alert.title == title and not alert.read 
                    for alert in self.alerts
                )
                
                if not existing:
                    self.add_alert(title, message, AlertLevel.CRITICAL, "⚠️")
                    alerts_added += 1
        
        return alerts_added
    
    def check_pending_orders(self):
        try:
            orders = self.db.get_commandes(actif_only=True)
            alerts_added = 0
            
            for order in orders:
                statut = order['statut'] if order['statut'] else None
                if statut in ['En attente', 'Pending', 'معلق']:
                    order_id = order['id'] if 'id' in order.keys() else None
                    title = f"📋 Pending Order #{order_id}"
                    message = f"Order from {order['fournisseur_nom']} - {order['date_commande']}"
                    
                    existing = any(
                        alert.title == title and not alert.read 
                        for alert in self.alerts
                    )
                    
                    if not existing:
                        self.add_alert(title, message, AlertLevel.WARNING, "📋")
                        alerts_added += 1
            
            return alerts_added
        except:
            return 0
    
    def check_pending_requests(self):
        try:
            requests = self.db.get_demandes_achat(actif_only=True)
            alerts_added = 0
            
            for req in requests:
                statut = req['statut'] if req['statut'] else None
                if statut in ['En attente', 'Pending', 'معلق']:
                    req_id = req['id'] if 'id' in req.keys() else None
                    title = f"📝 Pending Purchase Request #{req_id}"
                    message = f"Article: {req['article_nom']} - Qty: {req['quantite_demandee']}"
                    
                    existing = any(
                        alert.title == title and not alert.read 
                        for alert in self.alerts
                    )
                    
                    if not existing:
                        self.add_alert(title, message, AlertLevel.WARNING, "📝")
                        alerts_added += 1
            
            return alerts_added
        except:
            return 0
    
    def check_pending_service_requests(self):
        try:
            services = self.db.get_demandes_service(actif_only=True)
            alerts_added = 0
            
            for service in services:
                statut = service['statut'] if service['statut'] else None
                if statut != 'Résolu':
                    priorite = service['priorite'] if service['priorite'] else None
                    priority_emoji = {
                        'Urgente': '🔴',
                        'Haute': '🟠',
                        'Normale': '🟡',
                        'Basse': '🟢'
                    }.get(priorite, '🔵')
                    
                    title = f"{priority_emoji} Service Request: {service['titre']}"
                    message = f"Requester: {service['demandeur']} - Priority: {priorite}"
                    
                    existing = any(
                        alert.title == title and not alert.read 
                        for alert in self.alerts
                    )
                    
                    if not existing:
                        level = AlertLevel.CRITICAL if priorite == 'Urgente' else AlertLevel.WARNING
                        self.add_alert(title, message, level, priority_emoji)
                        alerts_added += 1
            
            return alerts_added
        except:
            return 0
    
    def check_maintenance_due(self):
        """Check for vehicles that need maintenance (vidange)"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Check vehicles needing oil change based on kilometers
            cursor.execute('''
                SELECT v.id, v.immatriculation, v.marque, v.modele, v.kilometrage_actuel,
                       v.km_dernier_vidange, v.intervalle_vidange
                FROM vehicules v
                WHERE v.actif = 1 
                AND v.km_dernier_vidange IS NOT NULL
                AND v.intervalle_vidange IS NOT NULL
                AND (v.kilometrage_actuel - v.km_dernier_vidange) >= v.intervalle_vidange * 0.9
            ''')
            
            vehicles = cursor.fetchall()
            conn.close()
            
            alerts_added = 0
            for vehicle in vehicles:
                km_since_last = vehicle['kilometrage_actuel'] - vehicle['km_dernier_vidange']
                remaining_km = vehicle['intervalle_vidange'] - km_since_last
                
                if remaining_km <= 0:
                    # Urgent - overdue
                    title = f"🔴 URGENT: Vidange {vehicle['immatriculation']}"
                    message = f"{vehicle['marque']} {vehicle['modele']} - En retard de {abs(remaining_km)} km!"
                    level = AlertLevel.CRITICAL
                    icon = "🔴"
                else:
                    # Warning - approaching
                    title = f"⚠️ Vidange bientôt: {vehicle['immatriculation']}"
                    message = f"{vehicle['marque']} {vehicle['modele']} - Reste {remaining_km} km"
                    level = AlertLevel.WARNING
                    icon = "⚠️"
                
                existing = any(
                    alert.title == title and not alert.read 
                    for alert in self.alerts
                )
                
                if not existing:
                    self.add_alert(title, message, level, icon)
                    alerts_added += 1
            
            return alerts_added
        except Exception as e:
            print(f"Error checking maintenance: {e}")
            return 0
    
    def check_stock_out(self):
        """Check for articles with zero stock"""
        try:
            articles = self.db.get_articles(actif_only=True)
            alerts_added = 0
            
            for article in articles:
                if article['stock_actuel'] == 0:
                    title = f"🔴 Rupture de stock: {article['nom']}"
                    message = f"Code: {article['code']} - Stock épuisé!"
                    
                    existing = any(
                        alert.title == title and not alert.read 
                        for alert in self.alerts
                    )
                    
                    if not existing:
                        self.add_alert(title, message, AlertLevel.CRITICAL, "🔴")
                        alerts_added += 1
            
            return alerts_added
        except Exception as e:
            print(f"Error checking stock out: {e}")
            return 0
    
    def check_all_alerts(self):
        total_added = 0
        total_added += self.check_low_stock()
        total_added += self.check_stock_out()
        total_added += self.check_maintenance_due()
        total_added += self.check_pending_orders()
        total_added += self.check_pending_requests()
        total_added += self.check_pending_service_requests()
        
        return total_added
    
    def get_alerts_by_level(self, level):
        return [alert for alert in self.alerts if alert.level == level]
    
    def get_critical_alerts(self):
        return self.get_alerts_by_level(AlertLevel.CRITICAL)
    
    def get_warning_alerts(self):
        return self.get_alerts_by_level(AlertLevel.WARNING)
    
    def get_info_alerts(self):
        return self.get_alerts_by_level(AlertLevel.INFO)
