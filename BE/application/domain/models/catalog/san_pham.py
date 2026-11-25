"""Sản phẩm lưu trực tiếp xuất xứ, đơn vị, nhóm và đóng gói."""

from datetime import date
from typing import Literal

from pydantic import Field, model_validator

from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.common.kieu_dung_chung import (
    Amount,
    Code,
    Input,
    LongText,
    ShortText,
)


class Product(Input):
    name_vi: ShortText
    name_en: ShortText | None = None
    hs_code: str | None = Field(default=None, pattern="^[0-9]{6,12}$")
    model: ShortText | None = None
    description: LongText | None = None
    brand: ShortText | None = None
    declared_price_usd: Amount | None = None
    country_code: str = Field(pattern=r"^[A-Z]{2}$")
    unit: ShortText
    category: ShortText | None = None
    packaging: ShortText | None = None
    clearance_date: date | None = None
    label: LongText | None = None
    lot_code: Code | None = None
    declaration_status: Literal["DRAFT", "DECLARED"] = "DRAFT"
    active: bool = True

    @model_validator(mode="after")
    def declared_fields(self):
        if self.declaration_status == "DECLARED" and (
            not self.hs_code or not self.name_en or self.declared_price_usd is None
        ):
            raise ValueError("SKU đã khai cần mã HS, tên tiếng Anh và đơn giá khai USD")
        return self


class ProductCreate(Product):
    sku: Code
    customer_id: PositiveID | None = None
