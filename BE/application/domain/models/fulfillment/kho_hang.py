"""Mô hình dữ liệu cho warehouses."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    StringConstraints,
    field_validator,
    model_validator,
)

from application.domain.models.common.kiem_tra import Address, Name

WarehouseCode = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9_-]{2,30}$")
]


class WarehouseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    warehouse_code: WarehouseCode
    name: Name
    address: Address
    country_code: Literal["CN", "VN"]

    @field_validator("warehouse_code", "country_code", mode="before")
    @classmethod
    def uppercase(cls, value):
        return value.strip().upper() if isinstance(value, str) else value


class WarehouseUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name | None = None
    address: Address | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def valid_patch(self):
        if not self.model_fields_set or any(
            getattr(self, key) is None for key in self.model_fields_set
        ):
            raise ValueError("Cần ít nhất một trường cập nhật không null")
        return self
