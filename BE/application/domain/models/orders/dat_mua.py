"""Dữ liệu báo giá, mua hàng, vận đơn."""

from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated, Literal

from pydantic import AwareDatetime, Field, model_validator

from application.domain.models.common.kiem_tra import Address, Name, Phone, PositiveID
from application.domain.models.common.kieu_dung_chung import (
    Amount,
    Code,
    Input,
    LongText,
    Percent,
    Quantity,
    Rate,
    ShortText,
)

PurchaseStatus = Literal["DRAFT", "QUOTED", "SUBMITTED", "PURCHASED", "COMPLETED", "CANCELLED"]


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


class InternationalFreight(Input):
    """Cước CN–VN. Số đo là tổng kg hoặc tổng m³ của lô hàng."""

    basis: Literal["KG", "CBM"]
    quantity: Rate
    unit_rate_vnd: Annotated[Amount, Field(gt=0)] | None = None
    vat_pct: Percent

    def breakdown(self):
        rate = self.unit_rate_vnd or Decimal(5000 if self.basis == "KG" else 1000000)
        cent = Decimal("0.01")
        net = (self.quantity * rate).quantize(cent, rounding=ROUND_HALF_UP)
        vat = (net * self.vat_pct / 100).quantize(cent, rounding=ROUND_HALF_UP)
        gross = net + vat
        if gross > Decimal("9999999999999999.99"):
            raise ValueError("Cước sau VAT vượt phạm vi số tiền hỗ trợ")
        return {
            **self.model_dump(mode="json"),
            "unit_rate_vnd": str(rate),
            "net_vnd": str(net),
            "vat_vnd": str(vat),
            "total_vnd": str(gross),
        }

    @model_validator(mode="after")
    def validate_total(self):
        self.breakdown()
        return self


class QuotePrice(Input):
    cny_to_vnd: Rate
    purchasing_fee_vnd: Amount
    shipping_fee_vnd: Amount | None = None
    freight: InternationalFreight | None = None
    note: LongText | None = None

    @model_validator(mode="after")
    def validate_shipping(self):
        if (self.freight is None) == (self.shipping_fee_vnd is None):
            raise ValueError("Chọn một trong hai trường freight và shipping_fee_vnd")
        return self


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
    freight: InternationalFreight | None = None
    recipient_name: Name
    recipient_phone: Phone
    recipient_address: Address
