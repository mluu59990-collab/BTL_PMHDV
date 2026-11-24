"""UC08: Đóng kiện, vận chuyển và lịch sử."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from application.application.use_cases.fulfillment import kien_hang as use_case
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.fulfillment.kien_hang import (
    PackageCreate,
    PackageStatus,
    PackageStatusUpdate,
    PackageUpdate,
)
from application.infrastructure.http.kho_van import Reader, ResourceID, Session, reader

router = APIRouter(tags=["Warehouses and Packages"])


async def operator(user: Annotated[dict, Depends(reader)]):
    if user["role"] not in ("ADMIN", "MANAGER"):
        raise HTTPException(403, "Chỉ ADMIN hoặc Quản lý được xử lý kiện")
    return user


Operator = Annotated[dict, Depends(operator)]


@router.post("/packages", status_code=201)
async def create_package(body: PackageCreate, actor: Operator, session: Session):
    return await use_case.create_package(body=body, actor=actor, session=session)


@router.get("/packages")
async def list_packages(
    actor: Reader,
    session: Session,
    order_id: PositiveID | None = None,
    warehouse_id: PositiveID | None = None,
    status: PackageStatus | None = None,
    search: str | None = Query(default=None, max_length=150),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=2147483647),
):
    return await use_case.list_packages(
        actor=actor,
        session=session,
        order_id=order_id,
        warehouse_id=warehouse_id,
        status=status,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.get("/packages/{package_id}")
async def get_package(package_id: ResourceID, actor: Reader, session: Session):
    return await use_case.get_package(package_id=package_id, actor=actor, session=session)


@router.patch("/packages/{package_id}")
async def update_package(
    package_id: ResourceID, body: PackageUpdate, actor: Operator, session: Session
):
    return await use_case.update_package(
        package_id=package_id, body=body, actor=actor, session=session
    )


@router.patch("/packages/{package_id}/status")
async def update_package_status(
    package_id: ResourceID, body: PackageStatusUpdate, actor: Operator, session: Session
):
    return await use_case.update_package_status(
        package_id=package_id, body=body, actor=actor, session=session
    )


@router.get("/packages/{package_id}/history")
async def package_history(
    package_id: ResourceID,
    actor: Reader,
    session: Session,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=2147483647),
):
    return await use_case.package_history(
        package_id=package_id, actor=actor, session=session, limit=limit, offset=offset
    )
