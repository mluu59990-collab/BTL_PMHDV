"""Dữ liệu đối tác, hồ sơ hóa đơn, tờ khai, hợp đồng và hóa đơn."""

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import Field, model_validator

from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.common.kieu_dung_chung import (
    Amount,
    Code,
    Input,
    LongText,
    Percent,
    Quantity,
    Rate,
    ShortText,
)

PartnerKind = Literal["EXPORTER", "IMPORTER", "CUSTOMS_BROKER", "CARRIER", "OTHER"]
Approval = Literal["SALES_DIRECTOR", "SALES_DEPUTY", "SALES_REVIEW", "GENERAL_DIRECTOR"]
Vehicle = Literal["TRUCK_13M", "TRUCK_17M", "CONTAINER_40", "CONTAINER_20"]
ContractStatus = Literal[
    "DRAFT",
    "PENDING_SALES_APPROVAL",
    "SALES_APPROVED",
    "DIRECTOR_SIGNED",
    "SENT_TO_CUSTOMER",
    "CUSTOMER_RETURNED",
    "ACCOUNTING_RECEIVED",
    "ARCHIVED",
    "CANCELLED",
]
InvoiceStatus = Literal[
    "WAITING",
    "DRAFT",
    "SALES_REVIEW",
    "SALES_APPROVED",
    "DIRECTOR_APPROVED",
    "OFFICIAL",
    "SENT_TO_CUSTOMER",
    "RETURNED_TO_ACCOUNTING",
    "COMPLETED",
    "CANCELLED",
]


class TradePartner(Input):
    name: ShortText
    english_name: ShortText | None = None
    contact: ShortText | None = None
    phone: ShortText | None = None
    partner_type: PartnerKind
    tax_code: ShortText | None = None
    address: LongText | None = None
    english_address: LongText | None = None
    active: bool = True
    note: LongText | None = None


class TradePartnerCreate(TradePartner):
    code: Code
    customer_id: PositiveID | None = None


class InvoiceCustomer(Input):
    name: ShortText
    party_type: Literal["COMPANY", "INDIVIDUAL"]
    tax_code: ShortText | None = None
    identity_number: ShortText | None = None
    representative: ShortText | None = None
    district: ShortText | None = None
    address: LongText
    active: bool = True
    note: LongText | None = None

    @model_validator(mode="after")
    def invoice_identity(self):
        if self.party_type == "COMPANY" and not self.tax_code:
            raise ValueError("Khách doanh nghiệp cần mã số thuế")
        if self.party_type == "INDIVIDUAL" and not (self.identity_number or self.tax_code):
            raise ValueError("Khách cá nhân cần mã số thuế hoặc số định danh")
        return self


class InvoiceCustomerCreate(InvoiceCustomer):
    code: Code
    customer_id: PositiveID


class LccFee(Input):
    amount_vnd: Amount
    effective_date: date
    note: LongText | None = None


class EstimateLine(Input):
    name: ShortText
    quantity: Quantity
    unit_value_usd: Amount
    import_duty_pct: Percent
    vat_pct: Percent


class DeclarationEstimate(Input):
    usd_to_vnd: Rate
    freight_usd: Amount = Decimal("0")
    insurance_usd: Amount = Decimal("0")
    lcc_vnd: Amount | None = None
    vehicle: Vehicle | None = None
    items: list[EstimateLine] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def lcc_option(self):
        if self.vehicle is not None and self.lcc_vnd is not None:
            raise ValueError("Chọn một trong vehicle hoặc lcc_vnd")
        return self


class CustomsLine(EstimateLine):
    product_id: PositiveID | None = None
    hs_code: str = Field(pattern=r"^[0-9]{6,12}$")
    name_en: ShortText
    unit_code: Code
    model: ShortText | None = None


class CustomsEntry(Input):
    lot_code: Code
    clearance_date: date
    exporter_id: PositiveID
    importer_id: PositiveID
    usd_to_vnd: Rate
    freight_usd: Amount = Decimal("0")
    insurance_usd: Amount = Decimal("0")
    lcc_vnd: Amount = Decimal("0")
    items: list[CustomsLine] = Field(min_length=1, max_length=100)
    note: LongText | None = None


class CustomsCreate(CustomsEntry):
    declaration_number: Code
    customer_id: PositiveID


class ContractDetails(Input):
    title: ShortText
    issued_on: date
    valid_until: date | None = None
    terms: LongText
    issuer_name: ShortText
    issuer_tax_code: ShortText | None = None
    issuer_address: LongText | None = None
    note: LongText | None = None

    @model_validator(mode="after")
    def period(self):
        if self.valid_until and self.valid_until < self.issued_on:
            raise ValueError("Ngày hiệu lực kết thúc không thể trước ngày lập")
        return self


class ContractCreate(ContractDetails):
    invoice_customer_id: PositiveID


class ContractTransition(Input):
    status: ContractStatus
    note: LongText | None = None
    attachment_id: PositiveID | None = None


class InvoiceLine(Input):
    description: ShortText
    quantity: Quantity
    unit_price_vnd: Amount
    vat_pct: Percent


class InvoiceDetails(Input):
    items: list[InvoiceLine] = Field(min_length=1, max_length=100)
    customs_entry_ids: list[PositiveID] = Field(default_factory=list, max_length=100)
    note: LongText | None = None

    @model_validator(mode="after")
    def unique_declarations(self):
        if len(set(self.customs_entry_ids)) != len(self.customs_entry_ids):
            raise ValueError("Tờ khai trong hóa đơn không được trùng")
        return self


class InvoiceCreate(InvoiceDetails):
    contract_id: PositiveID


class InvoiceTransition(Input):
    status: InvoiceStatus
    note: LongText | None = None
    attachment_id: PositiveID | None = None
    official_number: Code | None = None
    issued_on: date | None = None


class AssignApprover(Input):
    user_id: PositiveID
    permission: Approval
    enabled: bool
