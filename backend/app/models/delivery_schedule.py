from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)

from ._base import Base


class DeliveryDay(Base):
    __tablename__ = "delivery_days"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    order_no = Column(String(50), nullable=False)
    delivery_date = Column(String(10), nullable=False)
    week_start = Column(String(10), nullable=False)
    day_index = Column(Integer, nullable=False)
    menu_id = Column(Integer, nullable=True)
    status = Column(String(30), default="scheduled")
    completed_at = Column(DateTime, nullable=True)
    pause_reason = Column(Text, nullable=True)
    exception_reason = Column(Text, nullable=True)
    customer_name = Column(String(100), nullable=False)
    phone = Column(String(30), nullable=False)
    suburb = Column(String(100), nullable=False)
    address = Column(String(500), nullable=False)
    unit_number = Column(String(100), nullable=True)
    street_address = Column(String(500), nullable=True)
    postcode = Column(String(20), nullable=True)
    state = Column(String(50), nullable=True)
    country = Column(String(100), nullable=True)
    delivery_note = Column(Text, nullable=True)
    placement_image = Column(Text, nullable=True)
    drink_choice = Column(String(30), default="water")
    route_group = Column(String(10), nullable=True)
    stop_order = Column(Integer, nullable=True)
    assigned_driver_id = Column(Integer, nullable=True)
    batch_id = Column(String(64), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("order_id", "delivery_date", name="uk_delivery_day_order_date"),
        Index("idx_delivery_days_date_status", "delivery_date", "status"),
        Index("idx_delivery_days_order", "order_id"),
        Index("idx_delivery_days_route", "delivery_date", "route_group", "stop_order"),
    )


class OrderChangeLog(Base):
    __tablename__ = "order_change_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, nullable=True)
    order_no = Column(String(50), nullable=True)
    delivery_day_id = Column(Integer, nullable=True)
    action = Column(String(50), nullable=False)
    actor_type = Column(String(30), default="system")
    actor = Column(String(100), nullable=True)
    before_json = Column(Text, nullable=True)
    after_json = Column(Text, nullable=True)
    batch_id = Column(String(64), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_order_change_logs_order", "order_id"),
        Index("idx_order_change_logs_batch", "batch_id"),
    )


class BatchOperation(Base):
    __tablename__ = "batch_operations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    batch_id = Column(String(64), unique=True, nullable=False)
    action = Column(String(50), nullable=False)
    description = Column(String(255), nullable=True)
    status = Column(String(30), default="applied")
    before_json = Column(Text, nullable=True)
    after_json = Column(Text, nullable=True)
    actor = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    reverted_at = Column(DateTime, nullable=True)
