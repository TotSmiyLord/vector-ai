from app.config.db import SessionLocal
from app.models.transaction import Transaction
from app.models.client import Client
from datetime import datetime, timedelta, UTC

db = SessionLocal()

clients = db.query(Client).all()

for client in clients:

    transactions = [

        Transaction(
            client_id=client.id,
            type="transfer",
            amount=10000,
            from_account=client.phone,
            to_account="friend_1",
            created_at=datetime.now(UTC) - timedelta(days=1)
        ),

        Transaction(
            client_id=client.id,
            type="transfer",
            amount=5000,
            from_account=client.phone,
            to_account="friend_2",
            created_at=datetime.now(UTC) - timedelta(days=2)
        ),

        Transaction(
            client_id=client.id,
            type="utility",
            amount=20000,
            from_account=client.phone,
            to_account="electricity",
            created_at=datetime.now(UTC) - timedelta(days=3)
        ),

        Transaction(
            client_id=client.id,
            type="mobile",
            amount=15000,
            from_account=client.phone,
            to_account="uzmobile",
            created_at=datetime.now(UTC) - timedelta(days=4)
        ),

        Transaction(
            client_id=client.id,
            type="purchase",
            amount=12000,
            from_account=client.phone,
            to_account="korzinka",
            created_at=datetime.now(UTC) - timedelta(days=5)
        ),
    ]

    for t in transactions:
        db.add(t)

db.commit()
db.close()

print("✅ Transactions seeded")