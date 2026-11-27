"""Use case báo giá, mua hàng, vận đơn theo đơn."""

from datetime import timezone
from decimal import ROUND_HALF_UP, Decimal, localcontext

from application.application.services.ho_so import create, load, save
from application.domain.ngoai_le import UseCaseError
from application.domain.policies.dat_mua import FLOW
from application.domain.ports.luu_ho_so import Registry

CENT = Decimal("0.01")
MONEY_LIMIT = Decimal("9999999999999999.99")


async def check_products(store, actor, items, customer):
    for item in items:
        if item.product_id is None:
            continue
        product = await load(store, Registry.PRODUCT, item.product_id, actor)
        if product["customer_id"] not in (None, customer) or not product["data"]["active"]:
            raise UseCaseError(422, "SKU không hoạt động hoặc thuộc khách khác")


async def create_purchase(store, actor, body):
    if body.source_quote_id is not None:
        source = await load(store, Registry.PURCHASE, body.source_quote_id, actor)
        raise UseCaseError(409, f"Hãy tiếp tục xử lý báo giá {source['id']} thay vì tạo đơn mới")
    await check_products(store, actor, body.items, body.customer_id)
    data = body.model_dump(mode="json", exclude={"customer_id", "source_quote_id"})
    row = await create(
        store, Registry.PURCHASE, actor, data, status="DRAFT", customer=body.customer_id
    )
    await store.commit()
    return row


async def update_purchase(store, actor, record_id, body):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if row["status"] not in {"DRAFT", "QUOTED"}:
        raise UseCaseError(409, "Chỉ sửa thông tin đơn trước khi chốt báo giá")
    await check_products(store, actor, body.items, row["customer_id"])
    data = {**row["data"], **body.model_dump(mode="json")}
    data.pop("quote", None)
    updated = await save(store, Registry.PURCHASE, row, actor, data, status="DRAFT")
    await store.commit()
    return updated


async def quote(store, actor, record_id, body):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if row["status"] not in {"DRAFT", "QUOTED"}:
        raise UseCaseError(409, "Chỉ ghi báo giá khi đơn đang DRAFT hoặc QUOTED")
    with localcontext() as context:
        context.prec = 64
        subtotal = sum(
            (Decimal(item["unit_price_cny"]) * item["quantity"] for item in row["data"]["items"]),
            Decimal("0"),
        )
        goods_vnd = (subtotal * body.cny_to_vnd).quantize(CENT, rounding=ROUND_HALF_UP)
        freight = body.freight.breakdown() if body.freight else None
        shipping = Decimal(freight["total_vnd"]) if freight else body.shipping_fee_vnd
        total = goods_vnd + body.purchasing_fee_vnd + shipping
    if total > MONEY_LIMIT:
        raise UseCaseError(422, "Tổng báo giá vượt phạm vi số tiền hỗ trợ")
    price = {
        **body.model_dump(mode="json", exclude={"freight"}),
        **({"freight": freight} if freight else {}),
        "shipping_fee_vnd": f"{shipping:.2f}",
        "goods_cny": f"{subtotal:.2f}",
        "goods_vnd": f"{goods_vnd:.2f}",
        "total_vnd": f"{total:.2f}",
    }
    updated = await save(
        store,
        Registry.PURCHASE,
        row,
        actor,
        {**row["data"], "quote": price},
        status="QUOTED",
        action="QUOTE",
    )
    await store.commit()
    return updated


async def change_status(store, actor, record_id, body):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    status, current = (body.status, row["status"])
    if status != current and status not in FLOW.get(current, set()):
        raise UseCaseError(409, "Chuyển trạng thái không hợp lệ; báo giá dùng API quote")
    if status == current and status != "COMPLETED":
        return row
    if status == "CANCELLED" and (not body.note):
        raise UseCaseError(422, "Cần ghi lý do hủy")
    if status == "COMPLETED":
        shipment = await store.purchase_shipment(record_id)
        if (
            not shipment
            or shipment["status"] != "DELIVERED"
            or (not {"CN", "VN"}.issubset(shipment["visited_countries"]))
        ):
            raise UseCaseError(409, "Cần giao đủ hàng và có mốc nhập kho CN/VN")
        if not await store.list(Registry.TRACKING, parent=record_id, limit=1):
            raise UseCaseError(409, "Cần ghi tracking của shop")
        summary = await store.purchase_payment_summary(actor["id"], record_id)
        if summary["amount_due"] != 0 or summary["refund_due"] != 0:
            raise UseCaseError(409, "Đơn chưa tất toán; cần thu đủ hoặc hoàn số tiền dư")
    data = dict(row["data"])
    if status == "SUBMITTED":
        data["kind"] = "ORDER"
    if body.note:
        data["last_status_note"] = body.note
    result = await save(store, Registry.PURCHASE, row, actor, data, status=status, action="STATUS")
    await store.commit()
    return result


async def link_shipment(store, actor, record_id, shipment_id):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if row["status"] not in {"PURCHASED"}:
        raise UseCaseError(409, "Chỉ gắn đơn vận chuyển khi đơn mua đang PURCHASED")
    linked = await store.purchase_shipment(record_id)
    if linked:
        if linked["id"] == shipment_id:
            return linked
        raise UseCaseError(409, "Đơn mua đã liên kết với một đơn vận chuyển")
    shipment = await store.shipment(shipment_id)
    if shipment is None or shipment["customer_id"] != row["customer_id"]:
        raise UseCaseError(404, "Không thấy đơn vận chuyển của cùng khách")
    if shipment["status"] == "CANCELLED":
        raise UseCaseError(409, "Đơn vận chuyển đã bị hủy")
    await store.link_shipment(record_id, shipment_id)
    await store.event(
        Registry.PURCHASE, record_id, actor["id"], "LINK_SHIPMENT", {"shipment_id": shipment_id}
    )
    await store.commit()
    return await store.purchase_shipment(record_id)


async def add_tracking(store, actor, record_id, body):
    order = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if order["status"] not in {"PURCHASED"}:
        raise UseCaseError(409, "Đơn chưa mua hoặc đã kết thúc")
    data = body.model_dump(mode="json")
    data["occurred_at"] = body.occurred_at.astimezone(timezone.utc).isoformat()
    row = await create(
        store,
        Registry.TRACKING,
        actor,
        data,
        customer=order["customer_id"],
        parent=record_id,
        status="RECORDED",
    )
    await store.commit()
    return row


async def list_tracking(store, actor, record_id, limit, offset):
    await load(store, Registry.PURCHASE, record_id, actor)
    return {
        "supplier_tracking": await store.list(
            Registry.TRACKING, parent=record_id, limit=limit, offset=offset
        ),
        "shipment": await store.purchase_shipment(record_id),
    }


async def create_shipment(store, actor, record_id, body):
    order = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    linked = await store.purchase_shipment(record_id)
    if linked:
        return linked
    if order["status"] != "PURCHASED":
        raise UseCaseError(409, "Xác nhận đã mua hàng trước khi tạo đơn vận chuyển")
    freight = body.freight.breakdown() if body.freight else order["data"]["quote"].get("freight")
    fee = freight["total_vnd"] if freight else order["data"]["quote"]["shipping_fee_vnd"]
    shipment = await store.create_purchase_shipment(
        order, actor["id"], body.model_dump(exclude={"freight"}), fee
    )
    await store.link_shipment(record_id, shipment["id"])
    await store.event(
        Registry.PURCHASE,
        record_id,
        actor["id"],
        "CREATE_SHIPMENT",
        {"shipment_id": shipment["id"], "freight": freight, "shipping_fee_vnd": fee},
    )
    await store.commit()
    return await store.purchase_shipment(record_id)
