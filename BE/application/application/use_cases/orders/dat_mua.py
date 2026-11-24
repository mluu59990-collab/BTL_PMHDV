"""Use case báo giá, mua hàng, vận đơn theo đơn."""

from datetime import timezone
from decimal import ROUND_HALF_UP, Decimal, localcontext

from application.application.services.ho_so import create, load, save
from application.domain.ngoai_le import UseCaseError
from application.domain.policies.dat_mua import FLOW
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.cau_hinh import get_settings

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
    if row["status"] not in {"DRAFT", "CHECK_RATE"}:
        raise UseCaseError(409, "Chỉ sửa thông tin đơn trước khi chốt báo giá")
    await check_products(store, actor, body.items, row["customer_id"])
    data = {**row["data"], **body.model_dump(mode="json")}
    data.pop("quote", None)
    updated = await save(store, Registry.PURCHASE, row, actor, data)
    await store.commit()
    return updated


async def quote(store, actor, record_id, body):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if row["status"] not in {"DRAFT", "CHECK_RATE"}:
        raise UseCaseError(409, "Chỉ ghi báo giá khi đơn còn nháp hoặc đang kiểm tra cước")
    with localcontext() as context:
        context.prec = 64
        subtotal = sum(
            (Decimal(item["unit_price_cny"]) * item["quantity"] for item in row["data"]["items"]),
            Decimal("0"),
        )
        goods_vnd = (subtotal * body.cny_to_vnd).quantize(CENT, rounding=ROUND_HALF_UP)
        total = goods_vnd + body.purchasing_fee_vnd + body.shipping_fee_vnd
    if total > MONEY_LIMIT:
        raise UseCaseError(422, "Tổng báo giá vượt phạm vi số tiền hỗ trợ")
    price = {
        **body.model_dump(mode="json"),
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


def validate_step_role(actor, status):
    allowed = {
        "PURCHASED": {"ADMIN", "MANAGER", "SALE"},
        "CN_WAREHOUSE": {"ADMIN", "MANAGER"},
        "VN_WAREHOUSE": {"ADMIN", "MANAGER"},
        "RECEIVED": {"ADMIN", "MANAGER"},
    }.get(status, {"ADMIN", "MANAGER", "SALE"})
    if actor["role"] not in allowed:
        raise UseCaseError(403, "Vai trò không được thực hiện bước này")


async def change_status(store, actor, record_id, body):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    current = row["status"]
    status = body.status
    validate_step_role(actor, status)
    if status == current:
        return row
    data = dict(row["data"])
    allowed = {data.get("resume_status")} if current == "ON_HOLD" else FLOW.get(current, set())
    if status == "QUOTED" or status not in allowed:
        raise UseCaseError(409, "Bước chuyển trạng thái không hợp lệ. Báo giá phải qua API quote.")
    if status in {"CANCELLED", "ON_HOLD"} and not body.note:
        raise UseCaseError(422, "Cần ghi lý do hủy hoặc tạm dừng")
    if status == "ON_HOLD":
        data["resume_status"] = current
    elif current == "ON_HOLD":
        data.pop("resume_status", None)
    if status == "SUBMITTED":
        data["kind"] = "ORDER"
    if status in {"SHOP_DISPATCHED", "COMPLETED"} and not await store.list(
        Registry.TRACKING, parent=record_id, limit=1
    ):
        raise UseCaseError(409, "Cần ghi mã vận đơn của shop")
    if status in {"CN_WAREHOUSE", "VN_WAREHOUSE", "RECEIVED", "COMPLETED"}:
        shipment = await store.purchase_shipment(record_id)
        if shipment is None:
            raise UseCaseError(409, "Cần liên kết đơn vận chuyển trước khi ghi nhận hàng")
        if status in {"RECEIVED", "COMPLETED"} and shipment["status"] != "DELIVERED":
            raise UseCaseError(409, "Đơn vận chuyển chưa giao đủ hàng")
        required_countries = {
            "CN_WAREHOUSE": {"CN"},
            "VN_WAREHOUSE": {"VN"},
            "COMPLETED": {"CN", "VN"},
        }.get(status, set())
        if not required_countries.issubset(shipment["visited_countries"]):
            raise UseCaseError(409, "Chưa đủ mốc nhập kho trên đơn vận chuyển")
    if get_settings().receivables_enabled:
        finance = store.receivables(actor)
        if status in {"PURCHASED", "COMPLETED"} and get_settings().receivables_guard_enabled:
            await finance.guard(record_id, status)
        if status == "SUBMITTED":
            await finance.sync_order({**row, "data": data, "status": status})
    if body.note:
        data["last_status_note"] = body.note
    updated = await save(store, Registry.PURCHASE, row, actor, data, status=status, action="STATUS")
    if get_settings().receivables_enabled and status == "CANCELLED":
        await store.receivables(actor).sync_order(updated)
    await store.commit()
    return updated


async def link_shipment(store, actor, record_id, shipment_id):
    row = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if row["status"] not in {"PURCHASED", "SHOP_DISPATCHED"}:
        raise UseCaseError(409, "Chỉ gắn đơn vận chuyển sau khi mua và trước khi ghi nhận nhập kho")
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
    if get_settings().receivables_enabled:
        finance = store.receivables(actor)
        await finance.link_existing(row, shipment_id)
        await finance.sync_order(await store.get(Registry.PURCHASE, record_id))
    await store.event(
        Registry.PURCHASE, record_id, actor["id"], "LINK_SHIPMENT", {"shipment_id": shipment_id}
    )
    await store.commit()
    return await store.purchase_shipment(record_id)


async def add_tracking(store, actor, record_id, body):
    order = await load(store, Registry.PURCHASE, record_id, actor, write=True)
    if order["status"] not in {
        "PURCHASED",
        "SHOP_DISPATCHED",
        "CN_WAREHOUSE",
        "VN_WAREHOUSE",
        "RECEIVED",
    }:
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
    shipment = await store.create_purchase_shipment(order, actor["id"], body.model_dump())
    await store.link_shipment(record_id, shipment["id"])
    if get_settings().receivables_enabled:
        finance = store.receivables(actor)
        await finance.link_existing(order, shipment["id"])
        await finance.sync_order(await store.get(Registry.PURCHASE, record_id))
    await store.event(
        Registry.PURCHASE,
        record_id,
        actor["id"],
        "CREATE_SHIPMENT",
        {"shipment_id": shipment["id"]},
    )
    await store.commit()
    return await store.purchase_shipment(record_id)
