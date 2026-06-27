from sqlalchemy import Column, Integer, String, Text, DECIMAL, DateTime, func
from ._base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    phone = Column(String(30), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    wechat = Column(String(100))
    suburb = Column(String(100))
    address = Column(String(500))
    default_note = Column(Text)
    default_placement_image = Column(Text)
    total_orders = Column(Integer, default=0)
    total_spent = Column(DECIMAL(10, 2), default=0)
    internal_note = Column(Text)
    google_sub = Column(String(255), unique=True, nullable=True)
    apple_sub = Column(String(255), unique=True, nullable=True)
    email = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
