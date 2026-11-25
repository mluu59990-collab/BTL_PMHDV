"""Mô hình dữ liệu cho payments."""

from decimal import Decimal
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

from application.domain.models.common.kiem_tra import PositiveID

PaymentMethod = Literal["CASH", "BANK_TRANSFER"]


TransactionType = Literal["PAYMENT", "REFUND"]


Amount = Annotated[Decimal, Field(gt=0, max_digits=18, decimal_places=2, allow_inf_nan=False)]


Reference = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9_.:/-]{3,80}$")
]


class PaymentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount: Amount
    method: PaymentMethod
    reference_code: Reference

    @field_validator("reference_code")
    @classmethod
    def uppercase_reference(cls, value):
        return value.upper()


class PaymentCreate(PaymentInput):
    order_id: PositiveID
