from sqlalchemy import Column, Integer, String, Text, DateTime, func
from ._base import Base


class SiteContent(Base):
    __tablename__ = "site_content"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text)
    category = Column(String(50))
    group = Column(String(50), nullable=True, server_default="general")
    sort_order = Column(Integer, default=0, server_default="0")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
