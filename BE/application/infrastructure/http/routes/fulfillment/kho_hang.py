"""UC07: Quản lý kho CN/VN."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from application.application.use_cases.fulfillment import kho_hang as use_case
from application.domain.models.fulfillment.kho_hang import WarehouseCreate, WarehouseUpdate
from application.infrastructure.http.kho_van import Reader, ResourceID, Session, reader

router = APIRouter(tags=["Warehouses and Packages"])


async def administrator(user: Annotated[dict, Depends(reader)]):
    if user["role"] not in {"ADMIN", "MANAGER"}:
        raise HTTPException(403, "Chỉ ADMIN hoặc Quản lý được quản lý thông tin kho")
    return user


Administrator = Annotated[dict, Depends(administrator)]


@router.post("/warehouses", status_code=201)
async def create_warehouse(body: WarehouseCreate, actor: Administrator, session: Session):
    return await use_case.create_warehouse(body=body, actor=actor, session=session)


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


@router.patch("/warehouses/{warehouse_id}")
async def update_warehouse(
    warehouse_id: ResourceID, body: WarehouseUpdate, actor: Administrator, session: Session
):
    return await use_case.update_warehouse(
        warehouse_id=warehouse_id, body=body, actor=actor, session=session
    )


@router.delete("/warehouses/{warehouse_id}", status_code=204)
async def deactivate_warehouse(warehouse_id: ResourceID, actor: Administrator, session: Session):
    await use_case.deactivate_warehouse(warehouse_id=warehouse_id, actor=actor, session=session)
    return Response(status_code=204)
