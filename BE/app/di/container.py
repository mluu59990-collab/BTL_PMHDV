"""Composition root của Backend: gắn FastAPI với các nhóm nghiệp vụ."""

from fastapi import FastAPI

from app.di.infrastructure import create_identity
from app.infrastructure.config import get_settings
from app.infrastructure.http.auth import current_user
from app.infrastructure.http.routes import (
    customers,
    orders,
    packages,
    payments,
    profile,
    reports,
    sessions,
    user_admin,
    warehouses,
)
from app.infrastructure.http.server import create_http_app


def create_app() -> FastAPI:
    settings = get_settings()
    app = create_http_app(settings)
    app.state.identity = create_identity(settings)
    for router in (
        sessions.router,
        profile.router,
        user_admin.router,
        customers.create_customer_router(current_user),
        orders.create_order_router(current_user),
        warehouses.router,
        packages.router,
        payments.create_payment_router(current_user),
        reports.router,
    ):
        app.include_router(router)
    return app
