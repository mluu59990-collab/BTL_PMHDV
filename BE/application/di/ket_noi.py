"""Composition root của Backend: gắn FastAPI với các nhóm nghiệp vụ."""

from fastapi import FastAPI

from application.di.ha_tang import create_identity
from application.infrastructure.cau_hinh import get_settings
from application.infrastructure.http.may_chu import create_http_app
from application.infrastructure.http.routes.accounts import (
    dang_ky,
    dang_nhap,
    dang_xuat,
    lam_moi_phien,
)
from application.infrastructure.http.routes.accounts import ho_so_ca_nhan as profile
from application.infrastructure.http.routes.accounts import quan_tri_tai_khoan as user_admin
from application.infrastructure.http.routes.catalog import san_pham as catalog
from application.infrastructure.http.routes.customers import khach_hang as customers
from application.infrastructure.http.routes.documents import chung_tu as documents
from application.infrastructure.http.routes.finance import cong_no as receivables
from application.infrastructure.http.routes.finance import thanh_toan as payments
from application.infrastructure.http.routes.fulfillment import kho_hang as warehouses
from application.infrastructure.http.routes.fulfillment import kien_hang as packages
from application.infrastructure.http.routes.orders import dat_mua as purchasing
from application.infrastructure.http.routes.orders import don_hang as orders
from application.infrastructure.http.routes.reports import bao_cao as reports
from application.infrastructure.http.xac_thuc import current_user


def create_app() -> FastAPI:
    settings = get_settings()
    app = create_http_app(settings)
    app.state.identity = create_identity(settings)
    for router in (
        dang_ky.router,
        dang_nhap.router,
        lam_moi_phien.router,
        dang_xuat.router,
        profile.router,
        user_admin.router,
        customers.create_customer_router(current_user),
        orders.create_order_router(current_user),
        warehouses.router,
        packages.router,
        payments.create_payment_router(current_user),
        reports.router,
        catalog.router,
        purchasing.router,
        documents.router,
        receivables.router,
    ):
        app.include_router(router)
    return app
