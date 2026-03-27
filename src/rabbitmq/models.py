from pydantic import BaseModel, Field
from faststream.rabbit import RabbitQueue


class PaymentPayload(BaseModel):
    payment_id: int
    idempotency_key: str
    amount: float
    currency: str
    description: str
    meta: dict

class TaskMessage(BaseModel):
    payload: PaymentPayload = Field(..., description="The payload of the task message")


Q_PAYMENTS  = RabbitQueue(
    "payments.new",
    durable=True,
    arguments={
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": "payments.dlq",
    },
)

DLQ_PAYMENTS = RabbitQueue(
    "payments.dlq",
    durable=True,
)