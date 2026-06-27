from sqlalchemy import Column, Integer, String, DateTime, Boolean, Index, func
from ._base import Base


class EmailCode(Base):
    __tablename__ = "email_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=False)
    code = Column(String(6), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_email_codes_email", "email"),
    )
