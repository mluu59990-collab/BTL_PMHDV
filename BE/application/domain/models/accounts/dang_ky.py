"""Dữ liệu đầu vào cho dang ky."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)
    role: Literal["ADMIN", "MANAGER", "SALE"] = "SALE"
    username: str = Field(pattern=r"^[A-Za-z0-9_.-]{3,50}$")
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, pattern=r"^\+?[0-9]{8,15}$")

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value):
        if not value.strip():
            raise ValueError("Họ tên không được để trống")
        return value.strip()
