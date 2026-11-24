"""Dữ liệu báo giá, mua hàng, vận đơn."""

from typing import Literal

from pydantic import AwareDatetime, Field

from application.domain.models.common.kiem_tra import Address, Name, Phone, PositiveID
from application.domain.models.common.kieu_dung_chung import (
    Amount,
    Code,
    Input,
    LongText,
    Quantity,
    Rate,
    ShortText,
)

PurchaseStatus = Literal[
    "DRAFT",
    "CHECK_RATE",
    "QUOTED",
    "SUBMITTED",
    "WAIT_ACCOUNTANT",
    "PURCHASED",
    "SHOP_DISPATCHED",
    "CN_WAREHOUSE",
    "VN_WAREHOUSE",
    "RECEIVED",
    "COMPLETED",
    "ON_HOLD",
    "CANCELLED",
]


class PurchaseLine(Input):
    product_id: PositiveID | None = None
    name: ShortText
    quantity: Quantity
    unit_price_cny: Amount
    note: LongText | None = None


class PurchaseDetails(Input):
    items: list[PurchaseLine] = Field(min_length=1, max_length=100)
    note: LongText | None = None


class PurchaseCreate(PurchaseDetails):
    customer_id: PositiveID
    kind: Literal["QUOTE", "ORDER"] = "QUOTE"
    source_quote_id: PositiveID | None = None


class QuotePrice(Input):
    cny_to_vnd: Rate
    purchasing_fee_vnd: Amount
    shipping_fee_vnd: Amount
    note: LongText | None = None


class ChangePurchaseStatus(Input):
    status: PurchaseStatus
    note: LongText | None = None


class ShipmentLink(Input):
    shipment_id: PositiveID


class TrackingEntry(Input):
    tracking_code: Code
    carrier: ShortText
    status: ShortText
    occurred_at: AwareDatetime
    location: ShortText | None = None
    note: LongText | None = None


class ShipmentCreate(Input):
    recipient_name: Name
    recipient_phone: Phone
    recipient_address: Address
