from sqlalchemy import Column, Integer, String
from ._base import Base


class DeliveryArea(Base):
    __tablename__ = "delivery_areas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    suburb = Column(String(100), nullable=False)
    postcode = Column(String(20), nullable=True)
    status = Column(String(30), default="open")
    sort_order = Column(Integer, default=0)
