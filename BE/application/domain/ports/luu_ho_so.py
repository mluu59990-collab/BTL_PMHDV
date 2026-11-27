"""Cổng lưu hồ sơ CMS và giao dịch cho các use case mở rộng."""

from __future__ import annotations

from enum import StrEnum
from typing import Protocol


class Registry(StrEnum):
    PRODUCT = "products"
    PURCHASE = "purchase_orders"
    TRACKING = "purchase_tracking"
    PARTNER = "trade_partners"
    INVOICE_CUSTOMER = "invoice_customers"
    CONTRACT = "contracts"
    CUSTOMS = "customs_entries"
    INVOICE = "invoices"


class CmsStore(Protocol):
    async def get(self, entity: Registry, record_id: int, *, lock: bool = False) -> dict | None: ...

    async def find(self, entity: Registry, code: str) -> dict | None: ...

    async def list(self, entity: Registry, **filters) -> list[dict]: ...

    async def insert(
        self,
        entity: Registry,
        code: str,
        status: str,
        actor: int,
        data: dict,
        customer: int | None = None,
        parent: int | None = None,
    ) -> int: ...

    async def update(self, entity: Registry, record_id: int, status: str, data: dict) -> None: ...

    async def customer(self, customer_id: int, *, lock: bool = False) -> dict | None: ...

    async def event(
        self, entity: Registry, record_id: int, actor: int, action: str, payload: dict
    ) -> None: ...

    async def history(
        self, entity: Registry, record_id: int, limit: int, offset: int
    ) -> list[dict]: ...

    async def create_purchase_shipment(
        self, order: dict, actor: int, recipient: dict, fee: str
    ) -> dict: ...

    async def link_shipment(self, purchase_id: int, shipment_id: int) -> None: ...

    async def shipment(self, shipment_id: int) -> dict | None: ...

    async def purchase_shipment(self, purchase_id: int) -> dict | None: ...

    async def reserve_invoice_number(self, invoice_id: int, number: str) -> None: ...

    async def purchase_payment_summary(self, actor: int, purchase_id: int) -> dict: ...

    async def commit(self) -> None: ...
