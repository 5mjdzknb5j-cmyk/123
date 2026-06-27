from sqlalchemy import Column, Integer, String, Text, DECIMAL, DateTime, SmallInteger, Index, func
from ._base import Base


class RedeemCode(Base):
    __tablename__ = "redeem_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False)
    type = Column(String(30), nullable=False)
    amount = Column(DECIMAL(10, 2), default=0)
    applies_to = Column(String(30), default="all")
    max_use = Column(Integer, default=1)
    used_count = Column(Integer, default=0)
    bound_phone = Column(String(30))
    bound_customer = Column(String(100))
    bound_order_no = Column(String(50))
    used_at = Column(DateTime)
    batch_prefix = Column(String(30))
    expires_at = Column(DateTime)
    note = Column(Text)
    remark = Column(Text)
    is_active = Column(SmallInteger, default=1)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (Index("idx_redeem_code", "code"),)


class RedeemUsage(Base):
    __tablename__ = "redeem_usages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), nullable=False)
    order_no = Column(String(50), nullable=False)
    used_at = Column(DateTime, server_default=func.now())
