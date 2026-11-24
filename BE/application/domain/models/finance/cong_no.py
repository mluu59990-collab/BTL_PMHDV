"""Dữ liệu sổ công nợ mô phỏng, tiền VND luôn là Decimal."""

from datetime import timezone
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import AwareDatetime, Field, model_validator

from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.common.kieu_dung_chung import Amount, Input, LongText, Percent

PositiveAmount = Annotated[
    Decimal, Field(gt=0, max_digits=18, decimal_places=2, allow_inf_nan=False)
]
SignedAmount = Annotated[Decimal, Field(max_digits=18, decimal_places=2, allow_inf_nan=False)]
RequestKey = Annotated[str, Field(min_length=3, max_length=100, pattern=r"^[A-Za-z0-9_.:/-]+$")]


class Allocation(Input):
    order_id: PositiveID
    amount: PositiveAmount


class AllocationBatch(Input):
    idempotency_key: RequestKey
    allocations: list[Allocation] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def unique_orders(self):
        if len({line.order_id for line in self.allocations}) != len(self.allocations):
            raise ValueError("Mỗi đơn chỉ xuất hiện một lần trong một yêu cầu phân bổ")
        return self


class TransactionCreate(Input):
    customer_id: PositiveID
    transaction_type: Literal["RECEIPT", "REFUND"] = "RECEIPT"
    amount: PositiveAmount
    currency: Literal["VND"] = "VND"
    method: Literal["CASH", "BANK_TRANSFER"]
    reference_code: RequestKey
    idempotency_key: RequestKey
    original_receipt_id: PositiveID | None = None
    occurred_at: AwareDatetime
    reason: LongText


class Reason(Input):
    reason: LongText


class CreditRequest(Input):
    customer_id: PositiveID
    order_id: PositiveID | None = None
    approved_limit: PositiveAmount
    due_at: AwareDatetime
    reason: LongText
    idempotency_key: RequestKey


class FinancialPolicy(Input):
    require_settlement_on_completion: bool = True
    require_payment_before_delivery: bool = False
    purchase_payment_pct: Percent = Decimal(0)
    maker_checker_threshold: PositiveAmount = Decimal("100000000")


class Adjustment(Input):
    charge_type: Literal["SURCHARGE", "DISCOUNT", "ADJUSTMENT"]
    amount: SignedAmount
    collection_nature: Literal["COLLECTION", "SERVICE"] = "SERVICE"
    reason: LongText
    idempotency_key: RequestKey

    @model_validator(mode="after")
    def sign(self):
        if self.amount == 0 or (self.charge_type == "SURCHARGE" and self.amount < 0):
            raise ValueError("Phụ phí phải dương, điều chỉnh phải khác không")
        if self.charge_type == "DISCOUNT" and self.amount > 0:
            raise ValueError("Giảm trừ phải là số âm")
        return self


class FreightFinalization(Input):
    shipment_id: PositiveID
    amount: Amount
    version: RequestKey
    reason: LongText


class InvoiceAllocationBatch(AllocationBatch):
    collection_nature: Literal["COLLECTION", "SERVICE"] = "SERVICE"


def utc(value):
    return value.astimezone(timezone.utc).replace(tzinfo=None)
