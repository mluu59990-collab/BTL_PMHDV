"""Thu/hoàn toàn bộ tiền đơn mua hoặc cước đơn vận chuyển độc lập."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from pydantic import (
    AwareDatetime,
)

from application.application.use_cases.finance import thanh_toan as use_case
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.finance.thanh_toan import (
    PaymentCreate,
    PaymentInput,
    PaymentMethod,
    TransactionType,
)
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import get_procedures

ResourceID = Annotated[int, Path(gt=0, le=9223372036854775807)]


def create_payment_router(current_user):
    router = APIRouter(tags=["Payments"])

    async def reader(user: Annotated[dict, Depends(current_user)]):
        if user["role"] not in ("ADMIN", "MANAGER", "SALE"):
            raise HTTPException(403, "Không có quyền xem giao dịch")
        return user

    async def writer(user: Annotated[dict, Depends(reader)]):
        if user["role"] not in ("ADMIN", "MANAGER"):
            raise HTTPException(403, "Chỉ ADMIN hoặc Quản lý được ghi nhận thu/hoàn tiền")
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
        purchase_id: PositiveID | None = None,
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
            purchase_id=purchase_id,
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

    @router.get("/purchasing/orders/{purchase_id}/payment-summary")
    async def purchase_summary(purchase_id: ResourceID, actor: Reader, session: Session):
        return await use_case.purchase_payment_summary(purchase_id, actor, session)

    @router.post("/purchasing/orders/{purchase_id}/payments", status_code=201)
    async def purchase_payment(
        purchase_id: ResourceID,
        body: PaymentInput,
        response: Response,
        actor: Writer,
        session: Session,
    ):
        row = await use_case.record_purchase_payment(purchase_id, body, actor, session, "PAYMENT")
        if row["replayed"]:
            response.status_code = 200
        return row

    @router.post("/purchasing/orders/{purchase_id}/refunds", status_code=201)
    async def purchase_refund(
        purchase_id: ResourceID,
        body: PaymentInput,
        response: Response,
        actor: Writer,
        session: Session,
    ):
        row = await use_case.record_purchase_payment(purchase_id, body, actor, session, "REFUND")
        if row["replayed"]:
            response.status_code = 200
        return row

    return router
