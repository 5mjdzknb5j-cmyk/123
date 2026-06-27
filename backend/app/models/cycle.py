from sqlalchemy import Column, Integer, String, DateTime, SmallInteger, func
from ._base import Base


class Cycle(Base):
    __tablename__ = "cycles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    plan_code = Column(String(50), nullable=False)
    start_date = Column(String(10), nullable=False)
    end_date = Column(String(10), nullable=False)
    cutoff_at = Column(DateTime)
    capacity = Column(Integer, default=50)
    ordered_count = Column(Integer, default=0)
    is_open = Column(SmallInteger, default=1)
    created_at = Column(DateTime, server_default=func.now())
