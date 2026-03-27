import asyncio
import logging
import os
import random
from datetime import datetime, timezone

import httpx
from faststream import FastStream
from faststream.rabbit import RabbitBroker

from src.db import AsyncSession, Payment, PaymentStatusEnum
from src.rabbitmq.models import Q_PAYMENTS

DEFAULT_AMQP_URL = "amqp://user:password@rabbitmq:5672/"
broker = RabbitBroker(os.getenv("AMQP_URL", DEFAULT_AMQP_URL))
app = FastStream(broker)


@broker.subscriber(Q_PAYMENTS)
async def process_payment(data: dict):
    payment_id = data["payment_id"]
    logging.info("Processing payment %s", payment_id)

    await asyncio.sleep(random.uniform(2, 5))

    success = random.random() < 0.9
    status = PaymentStatusEnum.SUCCEEDED if success else PaymentStatusEnum.FAILED

    async with AsyncSession() as session:
        payment = await session.get(Payment, payment_id)
        if not payment:
            logging.error("Payment %s not found", payment_id)
            return

        payment.status = status
        payment.processed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        webhook_url = payment.webhook_url
        await session.commit()

    payload = {
        "payment_id": str(payment_id),
        "status": status.value,
    }

    async with httpx.AsyncClient(timeout=10) as client:
        for attempt in range(3):
            try:
                response = await client.post(webhook_url, json=payload)
                response.raise_for_status()
                logging.info("Webhook sent for %s", payment_id)
                return
            except Exception as exc:
                logging.warning(
                    "Webhook attempt %s/3 failed: %s",
                    attempt + 1,
                    exc,
                )
                if attempt < 2:
                    await asyncio.sleep(2**attempt)

    raise Exception(f"Webhook failed after 3 attempts for {payment_id}")
