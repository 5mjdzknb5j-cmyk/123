from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, func
from ._base import Base


class UserAddress(Base):
    __tablename__ = "user_addresses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    label = Column(String(50), default="")
    contact_name = Column(String(100), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    contact_wechat = Column(String(100), nullable=True)
    suburb = Column(String(100), nullable=False)
    address = Column(String(500), nullable=False)
    unit_number = Column(String(100), nullable=True)
    street_address = Column(String(500), nullable=True)
    postcode = Column(String(20), nullable=True)
    state = Column(String(50), nullable=True)
    country = Column(String(100), nullable=True)
    delivery_note = Column(Text, nullable=True)
    placement_image = Column(Text, nullable=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
