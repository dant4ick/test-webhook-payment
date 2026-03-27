import os

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from .main import Base, Outbox, OutboxStatusEnum, Payment, PaymentStatusEnum

DEFAULT_DB_URL_ASYNC = "postgresql+asyncpg://user:password@pgsql:5432/payment"
DATABASE_URL = os.getenv("DB_URL_ASYNC", DEFAULT_DB_URL_ASYNC)

db = create_async_engine(DATABASE_URL, echo=False)
AsyncSession = async_sessionmaker(db, expire_on_commit=False)

__all__ = [
    "AsyncSession",
    "Base",
    "DATABASE_URL",
    "IntegrityError",
    "Outbox",
    "OutboxStatusEnum",
    "Payment",
    "PaymentStatusEnum",
    "db",
    "select",
]
