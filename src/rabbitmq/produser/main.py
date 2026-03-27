import asyncio
import logging
import os

from faststream.rabbit import RabbitBroker

from src.db import AsyncSession, Outbox, OutboxStatusEnum, Payment, select
from src.rabbitmq.models import Q_PAYMENTS

DEFAULT_AMQP_URL = "amqp://user:password@rabbitmq:5672/"
broker = RabbitBroker(os.getenv("AMQP_URL", DEFAULT_AMQP_URL))


async def main():
    await broker.start()
    try:
        while True:
            try:
                async with AsyncSession() as session:
                    result = await session.execute(
                        select(Outbox)
                        .where(Outbox.state == OutboxStatusEnum.PENDING)
                        .limit(50)
                        .with_for_update(skip_locked=True)
                    )
                    events = result.scalars().all()

                    for event in events:
                        payment = await session.get(Payment, event.payment_id)
                        if not payment:
                            logging.error("Payment %s not found", event.payment_id)
                            event.state = OutboxStatusEnum.FAILED
                            continue

                        payload = {
                            "payment_id": payment.id,
                            "idempotency_key": event.idempotency_key,
                            "amount": payment.amount,
                            "currency": payment.currency,
                            "description": payment.description,
                            "meta": payment.meta,
                        }
                        await broker.publish(payload, queue=Q_PAYMENTS)
                        event.state = OutboxStatusEnum.SENT

                    await session.commit()

            except Exception as exc:
                logging.error("Outbox polling error: %s", exc)

            await asyncio.sleep(2)
    finally:
        await broker.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        logging.error("Error running producer: %s", exc)
        raise
