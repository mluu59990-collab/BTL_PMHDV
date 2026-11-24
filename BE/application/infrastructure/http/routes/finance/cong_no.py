"""API công nợ qua Gateway, giữ ba vai trò hiện hành."""

from decimal import Decimal
from functools import wraps
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import HTMLResponse, Response
from fastapi.routing import APIRoute

from application.application.use_cases.finance.cong_no import Receivables, manager
from application.application.use_cases.orders import dat_mua as purchasing
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.finance.cong_no import (
    Adjustment,
    AllocationBatch,
    CreditRequest,
    FinancialPolicy,
    FreightFinalization,
    InvoiceAllocationBatch,
    Reason,
    TransactionCreate,
)
from application.domain.models.orders.dat_mua import ChangePurchaseStatus, ShipmentLink
from application.domain.ngoai_le import UseCaseError
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.cau_hinh import get_settings
from application.infrastructure.db.cong_no import ReceivableStore
from application.infrastructure.db.phien_ket_noi import get_session
from application.infrastructure.http.phu_thuoc_ho_so import Finance, Limit, Offset, OrderViewer


async def get_store(session=Depends(get_session)):
    if not get_settings().receivables_enabled:
        raise UseCaseError(503, "Sổ công nợ đang tắt theo cấu hình")
    return ReceivableStore(session)


Store = Annotated[ReceivableStore, Depends(get_store)]


class MoneyRoute(APIRoute):
    """Xuất Decimal thành chuỗi, giữ độ chính xác trên client JavaScript."""

    def __init__(self, path, endpoint, **kwargs):
        @wraps(endpoint)
        async def encoded(*args, **kw):
            result = await endpoint(*args, **kw)
            if isinstance(result, Response):
                return result
            return jsonable_encoder(result, custom_encoder={Decimal: str})

        super().__init__(path, encoded, **kwargs)


router = APIRouter(tags=["Công nợ và thanh toán"], route_class=MoneyRoute)


@router.get("/finance/ui", response_class=HTMLResponse)
async def ui():
    return Path(__file__).parents[2].joinpath("static/cong_no.html").read_text()


@router.get("/purchasing/orders/{order_id}/financial-summary")
async def summary(order_id: PositiveID, store: Store, actor: OrderViewer):
    result = await Receivables(store, actor).summary(order_id)
    await store.commit()
    return result


@router.get("/purchasing/orders/{order_id}/charges")
async def charges(order_id: PositiveID, store: Store, actor: OrderViewer):
    await Receivables(store, actor).prepare(order_id)
    result = await store.rows(
        "SELECT * FROM khoan_phai_thu WHERE order_id=:id ORDER BY id", id=order_id
    )
    await store.commit()
    return {"items": result}


@router.post("/purchasing/orders/{order_id}/charges/adjustments", status_code=201)
async def adjustment(order_id: PositiveID, body: Adjustment, store: Store, actor: Finance):
    result = await Receivables(store, actor).adjustment(order_id, body)
    await store.commit()
    return result


@router.post("/purchasing/orders/{order_id}/charges/{charge_id}/approve")
async def approve_adjustment(
    order_id: PositiveID, charge_id: PositiveID, store: Store, actor: Finance
):
    result = await Receivables(store, actor).approve_adjustment(order_id, charge_id)
    await store.commit()
    return result


@router.get("/customers/{customer_id}/financial-policy")
async def policy(customer_id: PositiveID, store: Store, actor: OrderViewer):
    service = Receivables(store, actor)
    await service.customer(customer_id)
    return await service.policy(customer_id)


@router.put("/customers/{customer_id}/financial-policy")
async def set_policy(customer_id: PositiveID, body: FinancialPolicy, store: Store, actor: Finance):
    result = await Receivables(store, actor).set_policy(customer_id, body)
    await store.commit()
    return result


@router.post("/finance/transactions", status_code=201)
async def create_transaction(body: TransactionCreate, store: Store, actor: Finance):
    result = await Receivables(store, actor).create_transaction(body)
    await store.commit()
    return result


@router.get("/finance/transactions")
async def transactions(
    store: Store, actor: OrderViewer, customer_id: PositiveID, limit: Limit = 50, offset: Offset = 0
):
    service = Receivables(store, actor)
    await service.customer(customer_id)
    await service.sync_legacy(customer_id)
    result = await store.rows(
        "SELECT * FROM giao_dich_tien WHERE customer_id=:id ORDER BY id DESC LIMIT :limit OFFSET :offset",
        id=customer_id,
        limit=limit,
        offset=offset,
    )
    await store.commit()
    return {"items": result}


@router.get("/finance/transactions/{payment_id}")
async def transaction(payment_id: PositiveID, store: Store, actor: OrderViewer):
    service = Receivables(store, actor)
    row = await service.transaction(payment_id)
    allocations = await store.rows(
        "SELECT * FROM phan_bo_thanh_toan WHERE payment_id=:id ORDER BY id", id=payment_id
    )
    return {**row, "allocations": allocations}


@router.post("/finance/transactions/{payment_id}/confirm")
async def confirm(
    payment_id: PositiveID, store: Store, actor: Finance, body: AllocationBatch | None = None
):
    result = await Receivables(store, actor).confirm(payment_id, body)
    await store.commit()
    return result


@router.post("/finance/transactions/{payment_id}/allocations")
async def allocate(payment_id: PositiveID, body: AllocationBatch, store: Store, actor: Finance):
    result = await Receivables(store, actor).allocate(payment_id, body)
    await store.commit()
    return {"items": result}


@router.post("/finance/transactions/{payment_id}/{action}")
async def transaction_action(
    payment_id: PositiveID,
    action: Literal["reverse", "fail"],
    body: Reason,
    store: Store,
    actor: Finance,
):
    result = await Receivables(store, actor).change_transaction(payment_id, action, body.reason)
    await store.commit()
    return result


@router.get("/customers/{customer_id}/receivables")
async def customer_report(customer_id: PositiveID, store: Store, actor: OrderViewer):
    result = await Receivables(store, actor).customer_report(customer_id)
    await store.commit()
    return result


@router.post("/finance/credit-approvals", status_code=201)
async def request_credit(body: CreditRequest, store: Store, actor: OrderViewer):
    result = await Receivables(store, actor).request_credit(body)
    await store.commit()
    return result


@router.post("/finance/credit-approvals/{approval_id}/{action}")
async def credit_action(
    approval_id: PositiveID,
    action: Literal["approve", "revoke"],
    body: Reason,
    store: Store,
    actor: Finance,
):
    result = await Receivables(store, actor).credit_action(approval_id, action, body.reason)
    await store.commit()
    return result


@router.get("/documents/invoices/{invoice_id}/order-allocations")
async def invoice_allocations(invoice_id: PositiveID, store: Store, actor: OrderViewer):
    return {"items": await Receivables(store, actor).invoice_allocations(invoice_id)}


@router.post("/documents/invoices/{invoice_id}/order-allocations", status_code=201)
async def create_invoice_allocations(
    invoice_id: PositiveID, body: InvoiceAllocationBatch, store: Store, actor: Finance
):
    result = await Receivables(store, actor).invoice_allocations(invoice_id, body)
    await store.commit()
    return {"items": result}


@router.post("/documents/invoices/{invoice_id}/order-allocations/{allocation_id}/void")
async def void_invoice_allocation(
    invoice_id: PositiveID, allocation_id: PositiveID, body: Reason, store: Store, actor: Finance
):
    service = Receivables(store, actor)
    await service.invoice_allocations(invoice_id)
    row = await store.one(
        "SELECT * FROM phan_bo_hoa_don WHERE invoice_id=:invoice AND id=:id",
        invoice=invoice_id,
        id=allocation_id,
    )
    if not row:
        raise UseCaseError(404, "Không tìm thấy liên kết hóa đơn")
    await store.execute("UPDATE phan_bo_hoa_don SET status='VOID' WHERE id=:id", id=allocation_id)
    await service.audit(
        "invoices", invoice_id, "VOID_ALLOCATION", {"id": allocation_id, "reason": body.reason}
    )
    await store.commit()
    return {"id": allocation_id, "status": "VOID"}


@router.post("/purchasing/orders/{order_id}/complete")
async def complete(order_id: PositiveID, store: Store, actor: OrderViewer):
    result = await purchasing.change_status(
        store, actor, order_id, ChangePurchaseStatus(status="COMPLETED")
    )
    return result


@router.get("/purchasing/orders/{order_id}/shipments")
async def shipments(order_id: PositiveID, store: Store, actor: OrderViewer):
    await Receivables(store, actor).prepare(order_id)
    result = await store.rows(
        "SELECT l.shipment_id,o.ma_don AS order_code,o.trang_thai AS status,o.phi_van_chuyen AS shipping_fee "
        "FROM lien_ket_van_chuyen l JOIN don_hang o ON o.ma=l.shipment_id WHERE l.purchase_id=:id",
        id=order_id,
    )
    await store.commit()
    return {"items": result}


@router.post("/purchasing/orders/{order_id}/shipments", status_code=201)
async def additional_shipment(
    order_id: PositiveID, body: ShipmentLink, store: Store, actor: OrderViewer
):
    service = Receivables(store, actor)
    order = await service.order(order_id)
    if order["status"] not in {
        "PURCHASED",
        "SHOP_DISPATCHED",
        "CN_WAREHOUSE",
        "VN_WAREHOUSE",
        "RECEIVED",
    }:
        raise UseCaseError(409, "Chỉ gắn vận chuyển khi đơn đã mua và chưa hoàn tất")
    await service.link_existing(order, body.shipment_id)
    await service.sync_order(order)
    await service.sync_legacy(order["customer_id"])
    await service.audit("purchase_orders", order_id, "ADD_SHIPMENT", body.model_dump())
    await store.commit()
    return await store.purchase_shipment(order_id)


@router.post("/purchasing/orders/{order_id}/freight-finalizations")
async def finalize_freight(
    order_id: PositiveID, body: FreightFinalization, store: Store, actor: Finance
):
    service = Receivables(store, actor)
    order = await service.prepare(order_id)
    linked = await store.one(
        "SELECT * FROM lien_ket_van_chuyen WHERE purchase_id=:order AND shipment_id=:ship",
        order=order_id,
        ship=body.shipment_id,
    )
    if not linked:
        raise UseCaseError(422, "Vận chuyển chưa thuộc đơn mua")
    old = await store.one(
        "SELECT * FROM lich_su_ho_so WHERE entity='freight_finalization' AND record_id=:id "
        "AND JSON_UNQUOTE(JSON_EXTRACT(payload,'$.version'))=:version",
        id=body.shipment_id,
        version=body.version,
    )
    if old:
        if (
            Decimal(old["payload"]["amount"]) != body.amount
            or old["payload"]["reason"] != body.reason
        ):
            raise UseCaseError(409, "Phiên bản cước đã dùng với số tiền hoặc lý do khác")
        return await service.summary(order_id)
    await store.execute(
        "UPDATE don_hang SET phi_van_chuyen=:fee,ngay_cap_nhat=UTC_TIMESTAMP(6) WHERE ma=:id",
        fee=body.amount,
        id=body.shipment_id,
    )
    await service.audit(
        "freight_finalization", body.shipment_id, "FINALIZE", body.model_dump(mode="json")
    )
    await service.sync_order(order)
    result = await service.summary(order_id)
    await store.commit()
    return result


@router.post("/finance/reconciliation")
async def reconcile(store: Store, actor: Finance, customer_id: PositiveID | None = None):
    result = await Receivables(store, actor).reconcile(customer_id)
    await store.commit()
    return result


@router.get("/finance/reconciliation/exceptions")
async def exceptions(store: Store, actor: Finance, customer_id: PositiveID | None = None):
    return await reconcile(store, actor, customer_id)


@router.patch("/finance/reconciliation/exceptions/{source_key}/owner")
async def assign_exception(source_key: str, body: Reason, store: Store, actor: Finance):
    manager(actor)
    result = await store.execute(
        "UPDATE ngoai_le_doi_soat SET owner_id=:actor,detail=:reason WHERE source_key=:key",
        actor=actor["id"],
        reason=body.reason,
        key=source_key,
    )
    if result.rowcount == 0:
        raise UseCaseError(404, "Không tìm thấy ngoại lệ")
    await Receivables(store, actor).audit(
        "reconciliation", actor["id"], "ASSIGN", {"key": source_key, "reason": body.reason}
    )
    await store.commit()
    return {"source_key": source_key, "owner_id": actor["id"]}


@router.get("/finance/receivables")
async def receivables_report(
    store: Store,
    actor: OrderViewer,
    limit: Limit = 50,
    offset: Offset = 0,
    financial_status: Literal[
        "UNPAID",
        "PARTIALLY_PAID",
        "PAID",
        "OVERPAID",
        "CREDIT_APPROVED",
        "OVERDUE",
        "REFUND_PENDING",
    ]
    | None = None,
):
    service = Receivables(store, actor)
    customers = await store.rows(
        "SELECT ma AS id,ten AS name FROM khach_hang "
        "WHERE (:role<>'SALE' OR ma_nhan_vien_phu_trach=:actor) ORDER BY ma LIMIT :limit OFFSET :offset",
        role=actor["role"],
        actor=actor["id"],
        limit=limit,
        offset=offset,
    )
    items = []
    for customer in customers:
        report = await service.customer_report(customer["id"])
        report["customer_name"] = customer["name"]
        if financial_status:
            report["orders"] = [
                item for item in report["orders"] if item["financial_status"] == financial_status
            ]
            if not report["orders"]:
                continue
        items.append(report)
    await store.commit()
    return {"items": items, "limit": limit, "offset": offset}


@router.get("/finance/transactions/{payment_id}/history")
async def transaction_history(
    payment_id: PositiveID, store: Store, actor: OrderViewer, limit: Limit = 50, offset: Offset = 0
):
    await Receivables(store, actor).transaction(payment_id)
    return {"items": await store.history("financial_transaction", payment_id, limit, offset)}


@router.get("/purchasing/orders/{order_id}/financial-history")
async def financial_history(
    order_id: PositiveID, store: Store, actor: OrderViewer, limit: Limit = 50, offset: Offset = 0
):
    await Receivables(store, actor).order(order_id)
    return {"items": await store.history(Registry.PURCHASE, order_id, limit, offset)}
