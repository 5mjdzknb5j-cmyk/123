from sqlalchemy import Column, Integer, String, DateTime, func
from ._base import Base


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(200), nullable=False)
    role = Column(String(30), default="admin")
    created_at = Column(DateTime, server_default=func.now())
