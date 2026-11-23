"""Mô hình dữ liệu cho user_admin."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

Role = Literal["ADMIN", "SALE", "WAREHOUSE", "ACCOUNTANT", "CUSTOMER"]


UserStatus = Literal["ACTIVE", "INACTIVE", "LOCKED"]


class UserAccessUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Role | None = None
    status: UserStatus | None = None

    @model_validator(mode="after")
    def at_least_one(self):
        if self.role is None and self.status is None:
            raise ValueError("Cần role hoặc status")
        return self
