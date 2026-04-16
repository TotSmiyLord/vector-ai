from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.config.db import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    client_id = Column(Integer)  # кому принадлежит

    type = Column(String)  # transfer / payment / mobile / purchase

    amount = Column(Integer)

    from_account = Column(String)
    to_account = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)