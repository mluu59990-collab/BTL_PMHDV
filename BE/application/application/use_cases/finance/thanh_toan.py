"""Thu/hoàn toàn bộ đơn mua và cước đơn vận chuyển độc lập."""

from collections.abc import Mapping
from datetime import timezone
from typing import Any

from pydantic import AwareDatetime

from application.application.services.du_lieu_thanh_toan import payment_row
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.finance.thanh_toan import (
    PaymentCreate,
    PaymentMethod,
    TransactionType,
)
from application.domain.ngoai_le import ProcedureError, UseCaseError
from application.domain.ports.co_so_du_lieu import ProcedureSession


def payment_error(exc):
    code = exc.details[0]
    if code == 1062:
        raise UseCaseError(409, "Mã tham chiếu đang được dùng cho giao dịch khác") from None
    if code in (1205, 1213):
        raise UseCaseError(
            409, "Đơn đang được cập nhật đồng thời, vui lòng thử lại với cùng mã tham chiếu"
        ) from None
    if code == 1644:
        status, detail = {
            "FORBIDDEN": (403, "Không có quyền xem hoặc ghi giao dịch"),
            "NOT_FOUND": (404, "Không tìm thấy đơn hoặc giao dịch trong phạm vi truy cập"),
            "INVALID_PAYMENT": (422, "Dữ liệu giao dịch không hợp lệ"),
            "REFERENCE_CONFLICT": (409, "Mã tham chiếu đã tồn tại nhưng thông tin giao dịch khác"),
            "ORDER_NOT_PAYABLE": (
                409,
                "Đơn chưa ở bước được thu tiền; đơn mua cần SUBMITTED hoặc PURCHASED trở đi",
            ),
            "OVERPAYMENT": (409, "Số tiền thu vượt tổng tiền còn phải thu"),
            "OVER_REFUND": (409, "Số tiền hoàn vượt số đã thu ròng"),
            "LEDGER_INCONSISTENT": (
                409,
                "Dữ liệu thu/hoàn cũ không hợp lệ, cần quản trị viên đối soát",
            ),
        }.get(str(exc.details[1]), (409, "Không thể xử lý giao dịch"))
        raise UseCaseError(status, detail) from None
    raise exc


async def read_one(session, statement, params):
    try:
        result = await session.call(statement, params)
        row = result.mappings().first()
        if row is None:
            raise UseCaseError(404, "Không tìm thấy đơn hoặc giao dịch trong phạm vi truy cập")
        return payment_row(row)
    except ProcedureError as exc:
        await session.rollback()
        payment_error(exc)


async def record_payment(session, actor, body, transaction_type):
    try:
        result = await session.call(
            "CALL sp_record_shipment_payment(:actor,:order_id,:amount,:type,:method,:reference_code)",
            {"actor": actor["id"], "type": transaction_type, **body.model_dump(mode="json")},
        )
        row = payment_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        payment_error(exc)


async def create_payment(body: PaymentCreate, actor: Mapping[str, Any], session: ProcedureSession):
    row = await record_payment(session, actor, body, "PAYMENT")
    return row


async def create_refund(body: PaymentCreate, actor: Mapping[str, Any], session: ProcedureSession):
    row = await record_payment(session, actor, body, "REFUND")
    return row


async def list_payments(
    actor: Mapping[str, Any],
    session: ProcedureSession,
    order_id: PositiveID | None,
    purchase_id: PositiveID | None,
    transaction_type: TransactionType | None,
    method: PaymentMethod | None,
    date_from: AwareDatetime | None,
    date_to: AwareDatetime | None,
    search: str | None,
    limit: int,
    offset: int,
):
    if date_from and date_to and (date_from > date_to):
        raise UseCaseError(422, "date_from không được sau date_to")
    params = {
        "actor": actor["id"],
        "order": order_id,
        "purchase": purchase_id,
        "type": transaction_type,
        "method": method,
        "start": date_from.astimezone(timezone.utc).replace(tzinfo=None) if date_from else None,
        "end": date_to.astimezone(timezone.utc).replace(tzinfo=None) if date_to else None,
        "search": search.strip() if search else None,
        "limit": limit,
        "offset": offset,
    }
    try:
        result = await session.call(
            "CALL sp_list_money_entries(:actor,:order,:purchase,:type,:method,:start,:end,:search,:limit,:offset)",
            params,
        )
        return {
            "items": [payment_row(row) for row in result.mappings().all()],
            "limit": limit,
            "offset": offset,
        }
    except ProcedureError as exc:
        await session.rollback()
        payment_error(exc)


async def get_payment(payment_id: int, actor: Mapping[str, Any], session: ProcedureSession):
    return await read_one(
        session, "CALL sp_get_money_entry(:actor,:id)", {"actor": actor["id"], "id": payment_id}
    )


async def order_payment_summary(order_id: int, actor: Mapping[str, Any], session: ProcedureSession):
    return await read_one(
        session,
        "CALL sp_shipment_payment_summary(:actor,:order)",
        {"actor": actor["id"], "order": order_id},
    )


async def purchase_payment_summary(purchase_id, actor, session):
    return await read_one(
        session,
        "CALL sp_purchase_payment_summary(:actor,:purchase)",
        {"actor": actor["id"], "purchase": purchase_id},
    )


async def record_purchase_payment(purchase_id, body, actor, session, transaction_type):
    try:
        result = await session.call(
            "CALL sp_record_purchase_payment(:actor,:purchase,:amount,:type,:method,:reference_code)",
            {
                "actor": actor["id"],
                "purchase": purchase_id,
                "type": transaction_type,
                **body.model_dump(mode="json"),
            },
        )
        row = payment_row(result.mappings().one())
        await session.commit()
        return row
    except ProcedureError as exc:
        await session.rollback()
        payment_error(exc)
