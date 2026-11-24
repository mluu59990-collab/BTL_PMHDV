"""Mô hình dữ liệu cho packages."""

from decimal import Decimal
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from application.domain.models.common.kiem_tra import Note, PositiveID

Weight = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=3, allow_inf_nan=False)]


Dimension = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2, allow_inf_nan=False)]


PackageStatus = Literal["CREATED", "IN_WAREHOUSE", "IN_TRANSIT", "DELIVERED", "CANCELLED"]


TrackingCode = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9_-]{3,50}$")
]


class PackageItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_item_id: PositiveID
    quantity: int = Field(strict=True, gt=0, le=2147483647)


PackageItems = Annotated[list[PackageItem], Field(min_length=1, max_length=100)]


class PackageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_id: PositiveID
    weight_kg: Weight
    length_cm: Dimension
    width_cm: Dimension
    height_cm: Dimension
    items: PackageItems
    tracking_code: TrackingCode | None = None
    note: Note | None = None

    @field_validator("tracking_code")
    @classmethod
    def uppercase(cls, value):
        return value.upper() if value is not None else None

    @field_validator("items")
    @classmethod
    def unique_items(cls, value):
        if len({item.order_item_id for item in value}) != len(value):
            raise ValueError("Mỗi dòng hàng chỉ xuất hiện một lần trong kiện")
        return value


class PackageUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    weight_kg: Weight | None = None
    length_cm: Dimension | None = None
    width_cm: Dimension | None = None
    height_cm: Dimension | None = None
    items: PackageItems | None = None

    @model_validator(mode="after")
    def valid_patch(self):
        if not self.model_fields_set or any(
            getattr(self, key) is None for key in self.model_fields_set
        ):
            raise ValueError("Cần ít nhất một trường cập nhật không null")
        if self.items is not None:
            PackageCreate.unique_items(self.items)
        return self


class PackageStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: PackageStatus
    warehouse_id: PositiveID | None = None
    note: Note | None = None

    @model_validator(mode="after")
    def valid_warehouse(self):
        if (self.status == "IN_WAREHOUSE") != (self.warehouse_id is not None):
            raise ValueError(
                "Chỉ IN_WAREHOUSE yêu cầu warehouse_id; trạng thái khác phải bỏ hoặc để null"
            )
        return self
