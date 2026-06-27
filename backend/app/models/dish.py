from sqlalchemy import Column, Integer, String, Text, DateTime, func

from ._base import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    category = Column(String(30), nullable=False)
    spice_level = Column(Integer, default=0)
    flavor_tags = Column(Text, default="[]")
    description = Column(Text, default="")
    status = Column(String(20), default="active")
    created_at = Column(DateTime, server_default=func.now())
