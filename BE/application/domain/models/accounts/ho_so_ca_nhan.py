"""Mô hình dữ liệu cho profile."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from application.domain.models.common.kiem_tra import Name, Phone


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: Name | None = None
    email: EmailStr | None = None
    phone: Phone | None = None

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set or (
            "full_name" in self.model_fields_set and self.full_name is None
        ):
            raise ValueError("Cần ít nhất một trường cập nhật. Họ tên không được để trống.")
        return self


class PasswordChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current_password: str = Field(min_length=1, max_length=128, repr=False)
    new_password: str = Field(min_length=8, max_length=128, repr=False)
