"""Mô hình dữ liệu cho customers."""

from pydantic import BaseModel, ConfigDict, EmailStr, model_validator

from app.domain.models.validation import Address, Name, Phone, PositiveID


class CustomerCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name
    phone: Phone
    address: Address
    email: EmailStr | None = None
    user_id: PositiveID | None = None
    sale_id: PositiveID | None = None


class CustomerUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name | None = None
    phone: Phone | None = None
    address: Address | None = None
    email: EmailStr | None = None
    user_id: PositiveID | None = None
    sale_id: PositiveID | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def valid_patch(self):
        if not self.model_fields_set:
            raise ValueError("Cần ít nhất một trường cập nhật")
        for key in ("name", "phone", "address", "is_active"):
            if key in self.model_fields_set and getattr(self, key) is None:
                raise ValueError(f"{key} không được null")
        return self
