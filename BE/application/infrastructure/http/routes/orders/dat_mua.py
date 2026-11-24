"""REST API phân hệ Đặt hàng."""

from fastapi import APIRouter

from application.application.services.ho_so import history, load
from application.application.use_cases.orders import dat_mua as use_case
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.orders.dat_mua import (
    ChangePurchaseStatus,
    PurchaseCreate,
    PurchaseDetails,
    PurchaseStatus,
    QuotePrice,
    ShipmentCreate,
    ShipmentLink,
    TrackingEntry,
)
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.http.phu_thuoc_ho_so import (
    Commercial,
    Limit,
    Offset,
    OrderOperator,
    OrderViewer,
    Search,
    Store,
)

router = APIRouter(prefix="/purchasing", tags=["Đặt hàng"])


@router.post("/orders", status_code=201)
async def create_order(body: PurchaseCreate, store: Store, actor: Commercial):
    return await use_case.create_purchase(store, actor, body)


@router.get("/orders")
async def list_orders(
    store: Store,
    actor: OrderViewer,
    customer_id: PositiveID | None = None,
    status: PurchaseStatus | None = None,
    search: Search = None,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.PURCHASE,
            actor=actor,
            customer=customer_id,
            status=status,
            search=search,
            limit=limit,
            offset=offset,
        )
    }


@router.get("/orders/{order_id}")
async def get_order(order_id: PositiveID, store: Store, actor: OrderViewer):
    row = await load(store, Registry.PURCHASE, order_id, actor)
    return {**row, "shipment": await store.purchase_shipment(order_id)}


@router.put("/orders/{order_id}")
async def update_order(
    order_id: PositiveID, body: PurchaseDetails, store: Store, actor: Commercial
):
    return await use_case.update_purchase(store, actor, order_id, body)


@router.put("/orders/{order_id}/quote")
async def set_quote(order_id: PositiveID, body: QuotePrice, store: Store, actor: Commercial):
    return await use_case.quote(store, actor, order_id, body)


@router.patch("/orders/{order_id}/status")
async def change_status(
    order_id: PositiveID, body: ChangePurchaseStatus, store: Store, actor: OrderOperator
):
    return await use_case.change_status(store, actor, order_id, body)


@router.get("/orders/{order_id}/history")
async def order_history(
    order_id: PositiveID, store: Store, actor: OrderViewer, limit: Limit = 50, offset: Offset = 0
):
    return await history(store, Registry.PURCHASE, order_id, actor, limit, offset)


@router.put("/orders/{order_id}/shipment")
async def link_shipment(order_id: PositiveID, body: ShipmentLink, store: Store, actor: Commercial):
    return await use_case.link_shipment(store, actor, order_id, body.shipment_id)


@router.post("/orders/{order_id}/tracking", status_code=201)
async def add_tracking(order_id: PositiveID, body: TrackingEntry, store: Store, actor: Commercial):
    return await use_case.add_tracking(store, actor, order_id, body)


@router.get("/orders/{order_id}/tracking")
async def get_tracking(
    order_id: PositiveID, store: Store, actor: OrderViewer, limit: Limit = 50, offset: Offset = 0
):
    return await use_case.list_tracking(store, actor, order_id, limit, offset)


@router.post("/orders/{order_id}/shipment", status_code=201)
async def create_shipment(
    order_id: PositiveID, body: ShipmentCreate, store: Store, actor: Commercial
):
    return await use_case.create_shipment(store, actor, order_id, body)
