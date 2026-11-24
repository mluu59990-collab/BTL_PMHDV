"""Schema danh mục chuẩn, thông tin khai báo SKU và ủy quyền thương hiệu."""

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

CatalogKind = Literal["COUNTRY", "UNIT", "PACKAGE_TYPE", "CATEGORY"]


class CatalogEntry(Input):
    name: ShortText
    description: LongText | None = None
    active: bool = True


class BrandRight(Input):
    brand: ShortText
    grantor: ShortText
    grantee: ShortText
    exporter: ShortText | None = None
    importer: ShortText | None = None
    authorization_number: ShortText
    valid_from: date
    valid_to: date
    active: bool = True
    note: LongText | None = None

    @model_validator(mode="after")
    def validate_period(self):
        if self.valid_to < self.valid_from:
            raise ValueError("Ngày kết thúc phải từ ngày bắt đầu trở đi")
        return self


class BrandRightCreate(BrandRight):
    code: Code
    customer_id: PositiveID | None = None


class Product(Input):
    name_vi: ShortText
    name_en: ShortText | None = None
    hs_code: str | None = Field(default=None, pattern=r"^[0-9]{6,12}$")
    model: ShortText | None = None
    description: LongText | None = None
    brand: ShortText | None = None
    declared_price_usd: Amount | None = None
    country_code: Code
    unit_code: Code
    category_code: Code
    package_type_code: Code | None = None
    clearance_date: date | None = None
    label: LongText | None = None
    lot_code: Code | None = None
    brand_right_id: PositiveID | None = None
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
