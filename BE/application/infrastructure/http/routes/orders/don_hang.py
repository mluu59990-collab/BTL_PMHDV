"""Đơn vận chuyển: thông tin người nhận, hàng gửi, phạm vi truy cập và trạng thái."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query

from application.application.use_cases.orders import don_hang as use_case
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.orders.don_hang import (
    OrderCreate,
    OrderStatusUpdate,
    OrderUpdate,
    Status,
)
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import get_procedures

OrderID = Annotated[int, Path(gt=0, le=9223372036854775807)]


def create_order_router(current_user):
    router = APIRouter(prefix="/orders", tags=["Orders"])

    async def reader(user: Annotated[dict, Depends(current_user)]):
        if user["role"] not in ("ADMIN", "MANAGER", "SALE"):
            raise HTTPException(403, "Không có quyền truy cập đơn vận chuyển")
        return user

    async def writer(user: Annotated[dict, Depends(reader)]):
        if user["role"] not in ("ADMIN", "MANAGER", "SALE"):
            raise HTTPException(403, "Chỉ ADMIN hoặc SALE được quản lý đơn vận chuyển")
        return user

    @router.post("", status_code=201)
    async def create_order(
        body: OrderCreate,
        actor: Annotated[dict, Depends(writer)],
        session: Annotated[ProcedureSession, Depends(get_procedures)],
    ):
        return await use_case.create_order(body=body, actor=actor, session=session)

    @router.get("")
    async def list_orders(
        actor: Annotated[dict, Depends(reader)],
        session: Annotated[ProcedureSession, Depends(get_procedures)],
        customer_id: PositiveID | None = None,
        status: Status | None = None,
        search: str | None = Query(default=None, max_length=150),
        limit: int = Query(default=20, ge=1, le=100),
        offset: int = Query(default=0, ge=0, le=2147483647),
    ):
        return await use_case.list_orders(
            actor=actor,
            session=session,
            customer_id=customer_id,
            status=status,
            search=search,
            limit=limit,
            offset=offset,
        )

    @router.get("/{order_id}")
    async def get_order(
        order_id: OrderID,
        actor: Annotated[dict, Depends(reader)],
        session: Annotated[ProcedureSession, Depends(get_procedures)],
    ):
        return await use_case.get_order(order_id=order_id, actor=actor, session=session)

    @router.patch("/{order_id}")
    async def update_order(
        order_id: OrderID,
        body: OrderUpdate,
        actor: Annotated[dict, Depends(writer)],
        session: Annotated[ProcedureSession, Depends(get_procedures)],
    ):
        return await use_case.update_order(
            order_id=order_id, body=body, actor=actor, session=session
        )

    @router.patch("/{order_id}/status")
    async def update_order_status(
        order_id: OrderID,
        body: OrderStatusUpdate,
        actor: Annotated[dict, Depends(writer)],
        session: Annotated[ProcedureSession, Depends(get_procedures)],
    ):
        return await use_case.update_order_status(
            order_id=order_id, body=body, actor=actor, session=session
        )

    return router
