from datetime import datetime

from pydantic import BaseModel

from src.db import PaymentStatusEnum


class PaymentProcessRequest(BaseModel):
    amount: float
    currency: str
    description: str
    meta: dict
    webhook_url: str


class PaymentProcessResponse(BaseModel):
    payment_id: int
    status: PaymentStatusEnum
    created_at: datetime


class PaymentStatusResponse(BaseModel):
    payment_id: int
    status: PaymentStatusEnum
    amount: float
    currency: str
    description: str
    meta: dict
