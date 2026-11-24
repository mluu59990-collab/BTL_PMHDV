"""Mô hình dữ liệu cho orders."""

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

from application.domain.models.common.kiem_tra import Address, Name, Note, Phone, PositiveID

Status = Literal["PENDING", "CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"]


Money = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=2, allow_inf_nan=False)]


ItemName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]


OrderCode = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9_-]{3,40}$")
]


class OrderItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: ItemName
    quantity: int = Field(strict=True, gt=0, le=2147483647)
    note: Note | None = None


Items = Annotated[list[OrderItem], Field(min_length=1, max_length=100)]


class OrderCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    customer_id: PositiveID
    recipient_name: Name
    recipient_phone: Phone
    recipient_address: Address
    items: Items
    shipping_fee: Money = Decimal(0)
    note: Note | None = None
    order_code: OrderCode | None = None

    @field_validator("order_code")
    @classmethod
    def uppercase_code(cls, value):
        return value.upper() if value is not None else None


class OrderUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recipient_name: Name | None = None
    recipient_phone: Phone | None = None
    recipient_address: Address | None = None
    shipping_fee: Money | None = None
    note: Note | None = None
    items: Items | None = None

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set:
            raise ValueError("Cần ít nhất một trường cập nhật")
        for field in self.model_fields_set - {"note"}:
            if getattr(self, field) is None:
                raise ValueError(f"{field} không được null")
        return self


class OrderStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Status
