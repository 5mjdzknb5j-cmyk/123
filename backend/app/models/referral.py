from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, ForeignKey, Index, func
from ._base import Base


class ReferralCode(Base):
    __tablename__ = "referral_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    code = Column(String(50), unique=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_referral_codes_code", "code"),
    )


class ReferralRecord(Base):
    __tablename__ = "referral_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    referrer_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    referee_order_no = Column(String(50), nullable=False)
    referee_name = Column(String(100), default="")
    status = Column(String(30), default="pending")
    reward_amount = Column(DECIMAL(10, 2), default=0)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_referral_records_referrer", "referrer_user_id"),
    )
