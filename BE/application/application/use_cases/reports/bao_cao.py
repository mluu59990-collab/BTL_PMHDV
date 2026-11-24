"""Báo cáo đơn hàng, tồn kiện hiện tại và giao dịch theo kỳ."""

from collections.abc import Mapping
from datetime import timezone
from typing import Any

from pydantic import AwareDatetime

from application.application.services.du_lieu_thanh_toan import payment_row
from application.domain.ngoai_le import ProcedureError, UseCaseError
from application.domain.ports.co_so_du_lieu import ProcedureSession


async def report_rows(session: ProcedureSession, statement: str, params: dict):
    try:
        result = await session.call(statement, params)
        return result.mappings().all()
    except ProcedureError as exc:
        if exc.details[:2] == (1644, "FORBIDDEN"):
            raise UseCaseError(403, "Không có quyền đọc báo cáo") from None
        raise


async def order_report(actor: Mapping[str, Any], session: ProcedureSession):
    rows = await report_rows(session, "CALL sp_report_orders(:actor)", {"actor": actor["id"]})
    counts = dict.fromkeys(("PENDING", "CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"), 0)
    counts.update({row["status"]: row["order_count"] for row in rows})
    return {"total_orders": sum(counts.values()), "by_status": counts}


async def warehouse_report(actor: Mapping[str, Any], session: ProcedureSession):
    rows = await report_rows(session, "CALL sp_report_warehouses(:actor)", {"actor": actor["id"]})
    return {
        "items": [
            {**row, "is_active": bool(row["is_active"]), "weight_kg": str(row["weight_kg"])}
            for row in rows
        ]
    }


async def payment_report(
    actor: Mapping[str, Any],
    session: ProcedureSession,
    date_from: AwareDatetime,
    date_to: AwareDatetime,
):
    start = date_from.astimezone(timezone.utc)
    end = date_to.astimezone(timezone.utc)
    if start >= end:
        raise UseCaseError(422, "date_from phải trước date_to")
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
