"""Báo cáo đơn hàng, tồn kiện hiện tại và giao dịch theo kỳ."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime

from application.application.use_cases.reports import bao_cao as use_case
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import get_procedures
from application.infrastructure.http.xac_thuc import require_roles

router = APIRouter(prefix="/reports", tags=["Reports"])
Session = Annotated[ProcedureSession, Depends(get_procedures)]
OrderReader = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER"))]
WarehouseReader = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER"))]
PaymentReader = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER"))]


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
