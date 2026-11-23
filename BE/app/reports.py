"""Báo cáo đơn hàng, tồn kiện hiện tại và giao dịch theo kỳ."""

from datetime import timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import require_roles
from app.infrastructure.db.session import get_session
from app.payments import payment_row

router = APIRouter(prefix="/reports", tags=["Reports"])
Session = Annotated[AsyncSession, Depends(get_session)]
OrderReader = Annotated[dict, Depends(require_roles("ADMIN", "WAREHOUSE", "ACCOUNTANT"))]
WarehouseReader = Annotated[dict, Depends(require_roles("ADMIN", "WAREHOUSE"))]
PaymentReader = Annotated[dict, Depends(require_roles("ADMIN", "ACCOUNTANT"))]


async def report_rows(session: AsyncSession, statement: str, params: dict):
    try:
        result = await session.execute(text(statement), params)
        return result.mappings().all()
    except DBAPIError as exc:
        if exc.orig.args[:2] == (1644, "FORBIDDEN"):
            raise HTTPException(403, "Không có quyền đọc báo cáo") from None
        raise


@router.get("/orders")
async def order_report(actor: OrderReader, session: Session):
    rows = await report_rows(session, "CALL sp_report_orders(:actor)", {"actor": actor["id"]})
    counts = dict.fromkeys(("PENDING", "CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"), 0)
    counts.update({row["status"]: row["order_count"] for row in rows})
    return {"total_orders": sum(counts.values()), "by_status": counts}


@router.get("/warehouses")
async def warehouse_report(actor: WarehouseReader, session: Session):
    rows = await report_rows(session, "CALL sp_report_warehouses(:actor)", {"actor": actor["id"]})
    return {
        "items": [
            {**row, "is_active": bool(row["is_active"]), "weight_kg": str(row["weight_kg"])}
            for row in rows
        ]
    }


@router.get("/payments")
async def payment_report(
    actor: PaymentReader,
    session: Session,
    date_from: AwareDatetime,
    date_to: AwareDatetime,
):
    start = date_from.astimezone(timezone.utc)
    end = date_to.astimezone(timezone.utc)
    if start >= end:
        raise HTTPException(422, "date_from phải trước date_to")
    rows = await report_rows(
        session,
        "CALL sp_report_payments(:actor,:start,:end)",
        {
            "actor": actor["id"],
            "start": start.replace(tzinfo=None),
            "end": end.replace(tzinfo=None),
        },
    )
    return {"date_from": start, "date_to": end, **payment_row(rows[0])}
