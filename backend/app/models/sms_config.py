from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, func
from ._base import Base


class SmsConfig(Base):
    __tablename__ = "sms_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider = Column(String(30), unique=True, nullable=False)
    credentials = Column(Text, nullable=True)
    sign_name = Column(String(100), nullable=True)
    template_id = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    updated_by = Column(String(50), nullable=True)
