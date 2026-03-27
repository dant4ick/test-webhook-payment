import logging
import os
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Path, Security
from fastapi.security import APIKeyHeader

from src.api.models import (
    PaymentProcessRequest,
    PaymentProcessResponse,
    PaymentStatusResponse,
)
from src.db import AsyncSession, IntegrityError, Outbox, Payment, PaymentStatusEnum

_api_key_header = APIKeyHeader(name="X-API-Key")


async def verify_api_key(api_key: str = Security(_api_key_header)) -> None:
    expected = os.environ.get("API_KEY")
    if not expected or api_key != expected:
        raise HTTPException(status_code=403, detail="Invalid or missing API key.")


app = FastAPI(dependencies=[Depends(verify_api_key)])

logging.basicConfig(level=logging.INFO)


@app.post("/api/v1/payments", status_code=202)
async def process_payment(
    request: PaymentProcessRequest,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    async with AsyncSession() as session:
        try:
            payment = Payment(
                amount=request.amount,
                currency=request.currency,
                description=request.description,
                meta=request.meta,
                webhook_url=request.webhook_url,
            )
            session.add(payment)
            await session.flush()

            outbox = Outbox(
                payment_id=payment.id,
                idempotency_key=idempotency_key,
            )
            session.add(outbox)
            await session.commit()
        except IntegrityError as exc:
            await session.rollback()
            logging.error("Integrity error: %s", exc)
            raise HTTPException(
                status_code=400,
                detail="Payment with the same idempotency key already exists.",
            )
        except Exception as exc:
            await session.rollback()
            logging.error("Error processing payment: %s", exc)
            raise

        return PaymentProcessResponse(
            payment_id=payment.id,
            status=PaymentStatusEnum.PENDING,
            created_at=payment.created_at,
        )


@app.get("/api/v1/payments/{payment_id}")
async def get_payment(payment_id: int = Path(..., ge=1)):
    async with AsyncSession() as session:
        payment = await session.get(Payment, payment_id)
        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found.")

        return PaymentStatusResponse(
            payment_id=payment.id,
            status=payment.status,
            amount=payment.amount,
            currency=payment.currency,
            description=payment.description,
            meta=payment.meta,
        )
