from sqlalchemy import Column, Integer, String, Text, DateTime, SmallInteger, UniqueConstraint, func
from ._base import Base


class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, autoincrement=True)
    week_start = Column(String(10), nullable=False)
    day_index = Column(Integer, nullable=False)
    dish1 = Column(String(200), nullable=False)
    dish2 = Column(String(200), nullable=False)
    dish1_id = Column(Integer, nullable=True)
    dish2_id = Column(Integer, nullable=True)
    staple = Column(String(100), default="米饭 ×2")
    drink = Column(String(100), default="水 / 饮品 / 汤")
    side = Column(String(200))
    note = Column(Text)
    is_published = Column(SmallInteger, default=1)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (UniqueConstraint("week_start", "day_index", name="uk_week_day"),)
