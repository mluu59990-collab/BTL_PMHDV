"""Ghi nhận thu/hoàn phí vận chuyển, sổ giao dịch bất biến và số dư theo đơn."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from pydantic import (
    AwareDatetime,
)

from app.application.use_cases import payments as use_case
from app.domain.models.payments import PaymentCreate, PaymentMethod, TransactionType
from app.domain.models.validation import PositiveID
from app.domain.ports.database import ProcedureSession
from app.infrastructure.http.dependencies import get_procedures

ResourceID = Annotated[int, Path(gt=0, le=9223372036854775807)]


def create_payment_router(current_user):
    router = APIRouter(tags=["Payments"])

    async def reader(user: Annotated[dict, Depends(current_user)]):
        if user["role"] not in ("ADMIN", "ACCOUNTANT", "SALE", "CUSTOMER"):
            raise HTTPException(403, "Không có quyền xem giao dịch")
        return user

    async def writer(user: Annotated[dict, Depends(reader)]):
        if user["role"] not in ("ADMIN", "ACCOUNTANT"):
            raise HTTPException(403, "Chỉ ADMIN hoặc ACCOUNTANT được ghi nhận thu/hoàn tiền")
        return user

    Session = Annotated[ProcedureSession, Depends(get_procedures)]
    Reader = Annotated[dict, Depends(reader)]
    Writer = Annotated[dict, Depends(writer)]

    @router.post("/payments", status_code=201)
    async def create_payment(
        body: PaymentCreate, response: Response, actor: Writer, session: Session
    ):
        row = await use_case.create_payment(body=body, actor=actor, session=session)
        if row["replayed"]:
            response.status_code = 200
        return row

    @router.post("/payments/refunds", status_code=201)
    async def create_refund(
        body: PaymentCreate, response: Response, actor: Writer, session: Session
    ):
        row = await use_case.create_refund(body=body, actor=actor, session=session)
        if row["replayed"]:
            response.status_code = 200
        return row

    @router.get("/payments")
    async def list_payments(
        actor: Reader,
        session: Session,
        order_id: PositiveID | None = None,
        transaction_type: TransactionType | None = None,
        method: PaymentMethod | None = None,
        date_from: AwareDatetime | None = None,
        date_to: AwareDatetime | None = None,
        search: str | None = Query(default=None, max_length=80),
        limit: int = Query(default=20, ge=1, le=100),
        offset: int = Query(default=0, ge=0, le=2147483647),
    ):
        return await use_case.list_payments(
            actor=actor,
            session=session,
            order_id=order_id,
            transaction_type=transaction_type,
            method=method,
            date_from=date_from,
            date_to=date_to,
            search=search,
            limit=limit,
            offset=offset,
        )

    @router.get("/payments/{payment_id}")
    async def get_payment(payment_id: ResourceID, actor: Reader, session: Session):
        return await use_case.get_payment(payment_id=payment_id, actor=actor, session=session)

    @router.get("/orders/{order_id}/payment-summary")
    async def order_payment_summary(order_id: ResourceID, actor: Reader, session: Session):
        return await use_case.order_payment_summary(order_id=order_id, actor=actor, session=session)

    return router
