from sqlalchemy import Column, Integer, String, Text, DECIMAL, SmallInteger, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from ._base import Base


class Plan(Base):
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    subtitle = Column(String(200))
    price = Column(DECIMAL(10, 2), nullable=False)
    original_price = Column(DECIMAL(10, 2))
    per_meal_price = Column(DECIMAL(10, 2))
    weeks = Column(Integer, nullable=False, default=1)
    days_per_week = Column(Integer, nullable=False, default=5)
    dishes_per_day = Column(Integer, nullable=False, default=2)
    rice_per_day = Column(Integer, nullable=False, default=2)
    description = Column(Text)
    accent_color = Column(String(20), default="blue")
    is_active = Column(SmallInteger, default=1)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    features = relationship("PlanFeature", back_populates="plan", lazy="selectin")


class PlanFeature(Base):
    __tablename__ = "plan_features"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("plans.id", ondelete="CASCADE"), nullable=False)
    icon = Column(String(100))
    content = Column(String(500), nullable=False)
    sort_order = Column(Integer, default=0)
    is_active = Column(SmallInteger, default=1)

    plan = relationship("Plan", back_populates="features")
