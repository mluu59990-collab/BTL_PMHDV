"""Hai kho cố định Trung Quốc và Việt Nam; chỉ xem để chọn cho kiện."""

from fastapi import APIRouter, Query

from application.application.use_cases.fulfillment import kho_hang as use_case
from application.infrastructure.http.kho_van import Reader, ResourceID, Session

router = APIRouter(tags=["Warehouses and Packages"])


@router.get("/warehouses")
async def list_warehouses(
    actor: Reader,
    session: Session,
    active_only: bool = True,
    search: str | None = Query(default=None, max_length=150),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=2147483647),
):
    return await use_case.list_warehouses(
        actor=actor,
        session=session,
        active_only=active_only,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.get("/warehouses/{warehouse_id}")
async def get_warehouse(warehouse_id: ResourceID, actor: Reader, session: Session):
    return await use_case.get_warehouse(warehouse_id=warehouse_id, actor=actor, session=session)
