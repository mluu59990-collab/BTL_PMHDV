"""Báo cáo đơn hàng, tồn kiện hiện tại và giao dịch theo kỳ."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime

from app.application.use_cases import reports as use_case
from app.domain.ports.database import ProcedureSession
from app.infrastructure.http.auth import require_roles
from app.infrastructure.http.dependencies import get_procedures

router = APIRouter(prefix="/reports", tags=["Reports"])
Session = Annotated[ProcedureSession, Depends(get_procedures)]
OrderReader = Annotated[dict, Depends(require_roles("ADMIN", "WAREHOUSE", "ACCOUNTANT"))]
WarehouseReader = Annotated[dict, Depends(require_roles("ADMIN", "WAREHOUSE"))]
PaymentReader = Annotated[dict, Depends(require_roles("ADMIN", "ACCOUNTANT"))]


@router.get("/orders")
async def order_report(actor: OrderReader, session: Session):
    return await use_case.order_report(actor=actor, session=session)


@router.get("/warehouses")
async def warehouse_report(actor: WarehouseReader, session: Session):
    return await use_case.warehouse_report(actor=actor, session=session)


@router.get("/payments")
async def payment_report(
    actor: PaymentReader,
    session: Session,
    date_from: AwareDatetime,
    date_to: AwareDatetime,
):
    return await use_case.payment_report(
        actor=actor, session=session, date_from=date_from, date_to=date_to
    )
