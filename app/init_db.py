from app.config.db import engine, Base
from app.models.message import Message
from app.models.client import Client
from app.models.transaction import Transaction
Base.metadata.create_all(bind=engine)

print("✅ DB initialized")