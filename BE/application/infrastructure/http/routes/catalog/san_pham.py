"""REST API cho phân hệ Sản phẩm."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends

from application.application.services.ho_so import load
from application.application.use_cases.catalog import san_pham as catalog
from application.domain.models.catalog.san_pham import (
    Product,
    ProductCreate,
)
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.common.kieu_dung_chung import Code
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.http.duong_dan_ho_so import record_routes
from application.infrastructure.http.phu_thuoc_ho_so import (
    Commercial,
    Limit,
    Offset,
    Search,
    Store,
)
from application.infrastructure.http.xac_thuc import require_roles
from application.infrastructure.http.xuat_du_lieu import EXPORT_LIMIT, record_columns, spreadsheet

router = APIRouter(prefix="/catalog", tags=["Sản phẩm"])
read = require_roles("ADMIN", "MANAGER", "SALE")
Reader = Annotated[dict, Depends(read)]


@router.get("/products")
async def list_products(
    store: Store,
    actor: Reader,
    search: Search = None,
    customer_id: PositiveID | None = None,
    status: Literal["DRAFT", "DECLARED"] | None = None,
    category: str | None = None,
    lot_code: Code | None = None,
    active_only: bool = True,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.PRODUCT,
            search=search,
            status=status,
            customer=customer_id,
            actor=actor,
            fields={
                "category": category,
                "lot_code": lot_code,
                "active": "true" if active_only else None,
            },
            limit=limit,
            offset=offset,
        )
    }


@router.get("/products/export")
async def export_products(
    store: Store,
    actor: Reader,
    search: Search = None,
    customer_id: PositiveID | None = None,
    status: Literal["DRAFT", "DECLARED"] | None = None,
    category: str | None = None,
    lot_code: Code | None = None,
):
    rows = await store.list(
        Registry.PRODUCT,
        search=search,
        customer=customer_id,
        status=status,
        actor=actor,
        fields={"category": category, "lot_code": lot_code},
        limit=EXPORT_LIMIT + 1,
    )
    return spreadsheet(
        rows,
        record_columns(
            [
                ("Tên tiếng Việt", "name_vi"),
                ("Tên tiếng Anh", "name_en"),
                ("Mã HS", "hs_code"),
                ("Model", "model"),
                ("Thương hiệu", "brand"),
                ("Đơn giá USD", "declared_price_usd"),
                ("Mã nước", "country_code"),
                ("ĐVT", "unit"),
                ("Ngành hàng", "category"),
                ("Lô hàng", "lot_code"),
            ]
        ),
        "san-pham.xlsx",
    )


@router.post("/products", status_code=201)
async def create_product(body: ProductCreate, store: Store, actor: Commercial):
    return await catalog.create_product(store, actor, body)


@router.get("/products/{record_id}")
async def get_product(record_id: PositiveID, store: Store, actor: Reader):
    return await load(store, Registry.PRODUCT, record_id, actor)


@router.put("/products/{record_id}")
async def update_product(record_id: PositiveID, body: Product, store: Store, actor: Commercial):
    return await catalog.update_product(store, record_id, actor, body)


router.include_router(record_routes("/products", Registry.PRODUCT, read))
