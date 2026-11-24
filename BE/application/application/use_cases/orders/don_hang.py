"""Đơn vận chuyển: thông tin người nhận, hàng gửi, phạm vi truy cập và trạng thái."""

import json
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.orders.don_hang import (
    OrderCreate,
    OrderStatusUpdate,
    OrderUpdate,
    Status,
)
from application.domain.ngoai_le import ProcedureError, UseCaseError
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.cau_hinh import get_settings


def order_row(row):
    data = dict(row)
    data["shipping_fee"] = str(data["shipping_fee"])
    for key in ("created_at", "updated_at"):
        if isinstance(data[key], datetime):
            data[key] = data[key].replace(tzinfo=timezone.utc).isoformat()
    if "items" in data:
        if isinstance(data["items"], (str, bytes)):
            data["items"] = json.loads(data["items"])
        data["items"].sort(key=lambda item: item["id"])
    return data


def order_database_error(exc):
    code = exc.details[0]
    if code == 1062:
        raise UseCaseError(409, "Mã đơn đã tồn tại") from None
    if code in (1205, 1213):
        raise UseCaseError(409, "Đơn đang được cập nhật đồng thời, vui lòng thử lại") from None
    if code == 1451:
        raise UseCaseError(409, "Hàng gửi đã được đóng kiện, không thể thay thế") from None
    if code == 1644:
        status, detail = {
            "FORBIDDEN": (403, "Không có quyền thao tác đơn vận chuyển"),
            "NOT_FOUND": (404, "Không tìm thấy đơn hoặc khách hàng trong phạm vi truy cập"),
            "INACTIVE_CUSTOMER": (409, "Không thể tạo đơn cho khách đã ngừng hoạt động"),
            "INVALID_ITEMS": (422, "Danh sách hàng gửi không hợp lệ"),
            "INVALID_FEE": (422, "Phí vận chuyển không hợp lệ"),
            "INVALID_STATUS": (422, "Trạng thái không hợp lệ"),
            "ORDER_NOT_EDITABLE": (409, "Chỉ được sửa đơn đang PENDING"),
            "INVALID_TRANSITION": (409, "Không được chuyển trạng thái theo hướng này"),
            "ORDER_HAS_DEPENDENCIES": (409, "Đơn đã có kiện hàng hoặc giao dịch liên quan"),
            "PACKAGE_PROGRESS_MISMATCH": (
                409,
                "Trạng thái đơn phải khớp tiến độ thực tế của các kiện",
            ),
        }.get(str(exc.details[1]), (409, "Không thể xử lý đơn vận chuyển"))
        raise UseCaseError(status, detail) from None
    raise exc


async def create_order(body: OrderCreate, actor: Mapping[str, Any], session: ProcedureSession):
    params = body.model_dump(mode="json")
    params["order_code"] = body.order_code or "DH" + uuid4().hex.upper()
    params["items"] = json.dumps(params["items"], ensure_ascii=False)
    params["actor"] = actor["id"]
    try:
        result = await session.call(
            """CALL sp_create_order(
            :actor,:order_code,:customer_id,:recipient_name,:recipient_phone,
            :recipient_address,:shipping_fee,:note,:items)""",
            params,
        )
        row = order_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        order_database_error(exc)


async def list_orders(
    actor: Mapping[str, Any],
    session: ProcedureSession,
    customer_id: PositiveID | None,
    status: Status | None,
    search: str | None,
    limit: int,
    offset: int,
):
    try:
        result = await session.call(
            "CALL sp_list_orders(:actor,:customer,:status,:search,:limit,:offset)",
            {
                "actor": actor["id"],
                "customer": customer_id,
                "status": status,
                "search": search.strip() if search else None,
                "limit": limit,
                "offset": offset,
            },
        )
        return {
            "items": [order_row(row) for row in result.mappings().all()],
            "limit": limit,
            "offset": offset,
        }
    except ProcedureError as exc:
        order_database_error(exc)


async def get_order(order_id: int, actor: Mapping[str, Any], session: ProcedureSession):
    try:
        result = await session.call(
            "CALL sp_get_order(:actor,:id)", {"actor": actor["id"], "id": order_id}
        )
        row = result.mappings().first()
        if row is None:
            raise UseCaseError(404, "Không tìm thấy đơn trong phạm vi truy cập")
        return order_row(row)
    except ProcedureError as exc:
        order_database_error(exc)


async def update_order(
    order_id: int, body: OrderUpdate, actor: Mapping[str, Any], session: ProcedureSession
):
    try:
        result = await session.call(
            "CALL sp_update_order(:actor,:id,:patch)",
            {
                "actor": actor["id"],
                "id": order_id,
                "patch": body.model_dump_json(exclude_unset=True),
            },
        )
        row = order_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        order_database_error(exc)


async def update_order_status(
    order_id: int, body: OrderStatusUpdate, actor: Mapping[str, Any], session: ProcedureSession
):
    if (
        body.status == "DELIVERED"
        and get_settings().receivables_enabled
        and get_settings().receivables_guard_enabled
    ):
        await session.receivables(actor).guard_shipping(order_id)
    try:
        result = await session.call(
            "CALL sp_update_order_status(:actor,:id,:status)",
            {"actor": actor["id"], "id": order_id, "status": body.status},
        )
        row = order_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        order_database_error(exc)
