import enum
from sqlalchemy import ForeignKey, JSON
from datetime import datetime, timezone
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncAttrs

class Base(AsyncAttrs, DeclarativeBase):
    pass

class PaymentStatusEnum(str, enum.Enum):
    PENDING = 'pending'
    SUCCEEDED = 'succeeded'
    FAILED = 'failed'

class OutboxStatusEnum(str, enum.Enum):
    PENDING = 'pending'
    SENT = 'sent'
    FAILED = 'failed'

class CurrencyEnum(str, enum.Enum):
    RUB = 'RUB'
    USD = 'USD'
    EUR = 'EUR'
    GBP = 'GBP'

class Payment(Base):
    __tablename__ = 'payments'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    amount: Mapped[float] = mapped_column()
    currency: Mapped[CurrencyEnum] = mapped_column()
    description: Mapped[str] = mapped_column()
    meta: Mapped[dict] = mapped_column(JSON)
    status: Mapped[PaymentStatusEnum] = mapped_column(default=PaymentStatusEnum.PENDING)
    webhook_url: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    processed_at: Mapped[datetime | None] = mapped_column()
    
    outbox: Mapped["Outbox"] = relationship("Outbox", back_populates="payment", uselist=False)

class Outbox(Base):
    __tablename__ = 'outbox'

    payment_id: Mapped[int] = mapped_column(ForeignKey('payments.id', ondelete='CASCADE'), primary_key=True)
    idempotency_key: Mapped[str] = mapped_column(unique=True, nullable=False)
    state: Mapped[OutboxStatusEnum] = mapped_column(default=OutboxStatusEnum.PENDING)
    
    payment: Mapped[Payment] = relationship("Payment", back_populates="outbox")
