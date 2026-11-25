"""UC07: Quản lý kho CN/VN."""

from collections.abc import Mapping
from typing import Any

from application.application.services.kho_van import many, one
from application.domain.ports.co_so_du_lieu import ProcedureSession


async def list_warehouses(
    actor: Mapping[str, Any],
    session: ProcedureSession,
    active_only: bool,
    search: str | None,
    limit: int,
    offset: int,
):
    return await many(
        session,
        "CALL sp_list_warehouses(:actor,:active,:search,:limit,:offset)",
        {
            "actor": actor["id"],
            "active": active_only,
            "search": search.strip() if search else None,
            "limit": limit,
            "offset": offset,
        },
        limit,
        offset,
    )


async def get_warehouse(warehouse_id: int, actor: Mapping[str, Any], session: ProcedureSession):
    return await one(
        session, "CALL sp_get_warehouse(:actor,:id)", {"actor": actor["id"], "id": warehouse_id}
    )
