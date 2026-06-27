from sqlalchemy import Column, Integer, String, Text, DECIMAL, DateTime, Index, ForeignKey, func
from ._base import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_no = Column(String(50), unique=True, nullable=False)
    plan_code = Column(String(50), nullable=False)
    plan_name = Column(String(100), nullable=False)
    cycle_id = Column(Integer)
    cycle_name = Column(String(200), nullable=False)
    cycle_start = Column(String(10), nullable=False)
    cycle_end = Column(String(10), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    original_amount = Column(DECIMAL(10, 2))
    discount = Column(DECIMAL(10, 2), default=0)
    customer_name = Column(String(100), nullable=False)
    phone = Column(String(30), nullable=False)
    wechat = Column(String(100))
    suburb = Column(String(100), nullable=False)
    address = Column(String(500), nullable=False)
    delivery_note = Column(Text)
    placement_image = Column(Text)
    email = Column(String(200), nullable=True)
    unit_number = Column(String(100), nullable=True)
    street_address = Column(String(500), nullable=True)
    postcode = Column(String(20), nullable=True)
    state = Column(String(50), nullable=True)
    country = Column(String(100), nullable=True)
    drink_choice = Column(String(30), default="water")
    route_group = Column(String(10), nullable=True)
    stop_order = Column(Integer, nullable=True)
    assigned_driver_id = Column(Integer, nullable=True)
    pay_method = Column(String(30), nullable=False)
    pay_status = Column(String(30), default="pending")
    refund_amount = Column(DECIMAL(10, 2), default=0)
    refund_reason = Column(Text)
    refunded_at = Column(DateTime)
    redeem_code = Column(String(50))
    status = Column(String(30), default="submitted")
    source = Column(String(30), default="web")
    internal_note = Column(Text)
    stripe_session_id = Column(String(255), nullable=True)
    stripe_payment_intent = Column(String(255), nullable=True)
    pause_from = Column(String(10), nullable=True)
    pause_to = Column(String(10), nullable=True)
    parent_order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("idx_orders_phone", "phone"),
        Index("idx_orders_status", "status"),
        Index("idx_orders_cycle", "cycle_start"),
    )
