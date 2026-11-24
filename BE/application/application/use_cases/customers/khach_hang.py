"""API khách hàng: schema HTTP, giới hạn vai trò và gọi procedure có phạm vi dữ liệu."""

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

from application.domain.models.customers.khach_hang import CustomerCreate, CustomerUpdate
from application.domain.ngoai_le import ProcedureError, UseCaseError
from application.domain.ports.co_so_du_lieu import ProcedureSession


def customer_row(row):
    result = dict(row)
    result["is_active"] = bool(result["is_active"])
    for key in ("created_at", "updated_at"):
        if isinstance(result[key], datetime):
            result[key] = result[key].replace(tzinfo=timezone.utc).isoformat()
    return result


def database_error(exc):
    code = exc.details[0]
    if code == 1062:
        raise UseCaseError(409, "Tài khoản đã liên kết với một khách hàng") from None
    if code == 1644:
        status, detail = {
            "FORBIDDEN": (403, "Không có quyền thao tác khách hàng"),
            "NOT_FOUND": (404, "Không tìm thấy khách hàng trong phạm vi truy cập"),
            "INVALID_CUSTOMER_USER": (422, "user_id phải là tài khoản CUSTOMER đang hoạt động"),
            "INVALID_SALE": (422, "sale_id phải là tài khoản SALE đang hoạt động"),
        }.get(str(exc.details[1]), (409, "Không thể cập nhật khách hàng"))
        raise UseCaseError(status, detail) from None
    raise exc


async def list_customers(
    search: str | None,
    active_only: bool,
    limit: int,
    offset: int,
    actor: Mapping[str, Any],
    session: ProcedureSession,
):
    try:
        result = await session.call(
            "CALL sp_list_customers(:actor,:search,:active,:limit,:offset)",
            {
                "actor": actor["id"],
                "search": search.strip() if search else None,
                "active": active_only,
                "limit": limit,
                "offset": offset,
            },
        )
        return {
            "items": [customer_row(row) for row in result.mappings().all()],
            "limit": limit,
            "offset": offset,
        }
    except ProcedureError as exc:
        database_error(exc)


async def get_customer(customer_id: int, actor: Mapping[str, Any], session: ProcedureSession):
    try:
        result = await session.call(
            "CALL sp_get_customer(:actor,:id)", {"actor": actor["id"], "id": customer_id}
        )
        row = result.mappings().first()
        if row is None:
            raise UseCaseError(404, "Không tìm thấy khách hàng trong phạm vi truy cập")
        return customer_row(row)
    except ProcedureError as exc:
        database_error(exc)


async def create_customer(
    body: CustomerCreate, actor: Mapping[str, Any], session: ProcedureSession
):
    if actor["role"] not in {"ADMIN", "MANAGER"} and body.model_fields_set & {"sale_id"}:
        raise UseCaseError(403, "Chỉ quản lý được phân công SALE")
    try:
        result = await session.call(
            "CALL sp_create_customer(:actor,:name,:phone,:email,:address,:sale_id)",
            {"actor": actor["id"], **body.model_dump(mode="json")},
        )
        row = customer_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        database_error(exc)


async def update_customer(
    body: CustomerUpdate, customer_id: int, actor: Mapping[str, Any], session: ProcedureSession
):
    if actor["role"] not in {"ADMIN", "MANAGER"} and body.model_fields_set & {
        "sale_id",
        "is_active",
    }:
        raise UseCaseError(403, "Chỉ ADMIN được đổi liên kết, phân công và kích hoạt khách hàng")
    try:
        result = await session.call(
            "CALL sp_update_customer(:actor,:id,:patch)",
            {
                "actor": actor["id"],
                "id": customer_id,
                "patch": body.model_dump_json(exclude_unset=True),
            },
        )
        row = customer_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        database_error(exc)


async def deactivate_customer(
    customer_id: int, actor: Mapping[str, Any], session: ProcedureSession
):
    try:
        await session.call(
            "CALL sp_deactivate_customer(:actor,:id)",
            {"actor": actor["id"], "id": customer_id},
        )
        await session.commit()
        return
    except ProcedureError as exc:
        await session.rollback()
        database_error(exc)
