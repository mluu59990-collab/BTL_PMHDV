"""Thực thi procedure dùng chung cho kho và kiện."""

import json
from datetime import datetime, timezone
from decimal import Decimal

from application.domain.ngoai_le import ProcedureError, UseCaseError


def fulfillment_row(row):
    data = dict(row)
    for key, value in data.items():
        if isinstance(value, Decimal):
            data[key] = str(value)
        elif isinstance(value, datetime):
            data[key] = value.replace(tzinfo=timezone.utc).isoformat()
    if "is_active" in data:
        data["is_active"] = bool(data["is_active"])
    if "items" in data:
        if isinstance(data["items"], (str, bytes)):
            data["items"] = json.loads(data["items"])
        data["items"].sort(key=lambda item: item["id"])
    return data


def fulfillment_error(exc):
    code = exc.details[0]
    if code == 1062:
        raise UseCaseError(409, "Mã kho, mã vận đơn hoặc dòng hàng trong kiện đã tồn tại") from None
    if code in (1205, 1213):
        raise UseCaseError(409, "Dữ liệu đang được cập nhật đồng thời, vui lòng thử lại") from None
    if code == 1644:
        status, detail = {
            "FORBIDDEN": (403, "Không có quyền thao tác kho/kiện hàng"),
            "NOT_FOUND": (404, "Không tìm thấy dữ liệu trong phạm vi truy cập"),
            "WAREHOUSE_OCCUPIED": (
                409,
                "Kho còn kiện, cần xuất hết kiện trước khi ngừng hoạt động",
            ),
            "ORDER_NOT_PACKABLE": (409, "Chỉ đóng/xử lý kiện của đơn CONFIRMED hoặc SHIPPING"),
            "PACKAGE_NOT_EDITABLE": (409, "Chỉ sửa kiện CREATED của đơn CONFIRMED hoặc SHIPPING"),
            "INVALID_PACKAGE_ITEMS": (422, "Danh sách hàng đóng kiện không hợp lệ"),
            "ITEM_NOT_IN_ORDER": (422, "Dòng hàng không thuộc đơn của kiện"),
            "OVER_PACKED": (409, "Số lượng đóng kiện vượt số lượng còn lại trong đơn"),
            "INVALID_PACKAGE_STATUS": (422, "Trạng thái hoặc warehouse_id không hợp lệ"),
            "INVALID_PACKAGE_TRANSITION": (
                409,
                "Không được chuyển trạng thái hoặc đổi kho trực tiếp theo hướng này",
            ),
            "INVALID_WAREHOUSE": (422, "Kho không tồn tại hoặc đã ngừng hoạt động"),
        }.get(str(exc.details[1]), (409, "Không thể xử lý kho/kiện hàng"))
        raise UseCaseError(status, detail) from None
    raise exc


async def one(session, statement, params, *, write=False):
    try:
        result = await session.call(statement, params)
        row = result.mappings().first()
        if row is None:
            raise UseCaseError(404, "Không tìm thấy dữ liệu trong phạm vi truy cập")
        data = fulfillment_row(row)
        if write:
            await session.commit()
        return data
    except ProcedureError as exc:
        await session.rollback()
        fulfillment_error(exc)


async def many(session, statement, params, limit, offset):
    try:
        result = await session.call(statement, params)
        return {
            "items": [fulfillment_row(row) for row in result.mappings().all()],
            "limit": limit,
            "offset": offset,
        }
    except ProcedureError as exc:
        await session.rollback()
        fulfillment_error(exc)
