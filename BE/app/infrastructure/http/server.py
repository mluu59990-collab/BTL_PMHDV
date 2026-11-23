"""FastAPI adapter: auth từ Gateway, xử lý lỗi và health endpoint."""

import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.domain.exceptions import UseCaseError
from app.domain.ports.database import ProcedureSession
from app.infrastructure.config import Settings
from app.infrastructure.db.session import engine
from app.infrastructure.http.dependencies import get_procedures


@asynccontextmanager
async def lifespan(app):
    yield
    await engine.dispose()


def create_http_app(settings: Settings) -> FastAPI:
    app = FastAPI(
        title="Logistics Backend",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.exception_handler(UseCaseError)
    async def use_case_error(request: Request, exc: UseCaseError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        if request.scope["path"].rstrip("/") == "/auth/change-password":
            detail = [{key: error[key] for key in ("type", "loc", "msg")} for error in exc.errors()]
            return JSONResponse(status_code=422, content={"detail": detail})
        return await request_validation_exception_handler(request, exc)

    @app.middleware("http")
    async def require_gateway(request: Request, call_next):
        keys = request.headers.getlist("x-gateway-key")
        if len(keys) != 1 or not secrets.compare_digest(
            keys[0].encode(), settings.gateway_shared_secret.encode()
        ):
            return JSONResponse(status_code=403, content={"detail": "Chỉ nhận request qua gateway"})
        return await call_next(request)

    @app.get("/health")
    async def health(session: ProcedureSession = Depends(get_procedures)):
        await session.call("CALL sp_health()")
        return {"status": "ok", "database": "ok"}

    return app
