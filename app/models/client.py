from sqlalchemy import Column, Integer, String, JSON
from app.config.db import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String, unique=True, index=True)
    balance = Column(Integer, default=50000)
    card_last4 = Column(String)
    behavior = Column(JSON, default={})
    risk_score = Column(Integer, default=50)