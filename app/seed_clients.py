from app.config.db import SessionLocal
from app.models.client import Client

db = SessionLocal()

clients = [
    {"name": "Ulugbek", "phone": "943336776", "balance": 50001, "card_last4": "1234"},
    {"name": "Sarvar", "phone": "+998935554545", "balance": 50002, "card_last4": "5678"},
    {"name": "Javlonbek", "phone": "+99897776767", "balance": 50003, "card_last4": "9999"},
]

for c in clients:
    existing = db.query(Client).filter_by(phone=c["phone"]).first()

    if existing:
        # 🔥 ОБНОВЛЯЕМ
        existing.name = c["name"]
        existing.balance = c["balance"]
        existing.card_last4 = c["card_last4"]
    else:
        db.add(Client(**c))

db.commit()
db.close()

print("✅ Clients synced")