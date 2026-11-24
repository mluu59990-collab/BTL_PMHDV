"""UC08: Đóng kiện, vận chuyển và lịch sử."""

import json
from collections.abc import Mapping
from typing import Any
from uuid import uuid4

from application.application.services.kho_van import many, one
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.fulfillment.kien_hang import (
    PackageCreate,
    PackageStatus,
    PackageStatusUpdate,
    PackageUpdate,
)
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.cau_hinh import get_settings


async def create_package(body: PackageCreate, actor: Mapping[str, Any], session: ProcedureSession):
    values = body.model_dump(mode="json")
    return await one(
        session,
        "CALL sp_create_package(:actor,:order,:code,:metrics,:items,:note)",
        {
            "actor": actor["id"],
            "order": body.order_id,
            "code": body.tracking_code or "VD" + uuid4().hex.upper(),
            "metrics": body.model_dump_json(exclude={"items", "order_id", "tracking_code", "note"}),
            "items": json.dumps(values["items"]),
            "note": body.note,
        },
        write=True,
    )


async def list_packages(
    actor: Mapping[str, Any],
    session: ProcedureSession,
    order_id: PositiveID | None,
    warehouse_id: PositiveID | None,
    status: PackageStatus | None,
    search: str | None,
    limit: int,
    offset: int,
):
    return await many(
        session,
        "CALL sp_list_packages(:actor,:order,:warehouse,:status,:search,:limit,:offset)",
        {
            "actor": actor["id"],
            "order": order_id,
            "warehouse": warehouse_id,
            "status": status,
            "search": search.strip() if search else None,
            "limit": limit,
            "offset": offset,
        },
        limit,
        offset,
    )


async def get_package(package_id: int, actor: Mapping[str, Any], session: ProcedureSession):
    return await one(
        session, "CALL sp_get_package(:actor,:id)", {"actor": actor["id"], "id": package_id}
    )


async def update_package(
    package_id: int, body: PackageUpdate, actor: Mapping[str, Any], session: ProcedureSession
):
    return await one(
        session,
        "CALL sp_update_package(:actor,:id,:patch)",
        {
            "actor": actor["id"],
            "id": package_id,
            "patch": body.model_dump_json(exclude_unset=True),
        },
        write=True,
    )


async def update_package_status(
    package_id: int, body: PackageStatusUpdate, actor: Mapping[str, Any], session: ProcedureSession
):
    if (
        body.status == "DELIVERED"
        and get_settings().receivables_enabled
        and get_settings().receivables_guard_enabled
    ):
        await session.receivables(actor).guard_package(package_id)
    return await one(
        session,
        "CALL sp_update_package_status(:actor,:id,:status,:warehouse_id,:note)",
        {"actor": actor["id"], "id": package_id, **body.model_dump(mode="json")},
        write=True,
    )


async def package_history(
    package_id: int, actor: Mapping[str, Any], session: ProcedureSession, limit: int, offset: int
):
    return await many(
        session,
        "CALL sp_package_history(:actor,:id,:limit,:offset)",
        {"actor": actor["id"], "id": package_id, "limit": limit, "offset": offset},
        limit,
        offset,
    )
