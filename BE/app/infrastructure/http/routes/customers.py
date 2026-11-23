"""API khách hàng: schema HTTP, giới hạn vai trò và gọi procedure có phạm vi dữ liệu."""

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from app.application.use_cases import customers as use_case
from app.domain.models.customers import CustomerCreate, CustomerUpdate
from app.domain.ports.database import ProcedureSession
from app.infrastructure.http.dependencies import get_procedures


def create_customer_router(current_user):
    # Truyền dependency từ main.py để dùng chung xác thực, không tạo import vòng.
    router = APIRouter(prefix="/customers", tags=["Customers"])

    async def reader(user=Depends(current_user)):
        if user["role"] not in ("ADMIN", "SALE", "CUSTOMER"):
            raise HTTPException(403, "Không có quyền truy cập khách hàng")
        return user

    async def writer(user=Depends(reader)):
        if user["role"] == "CUSTOMER":
            raise HTTPException(403, "CUSTOMER chỉ được xem thông tin của mình")
        return user

    @router.get("")
    async def list_customers(
        search: str | None = Query(default=None, max_length=150),
        active_only: bool = True,
        limit: int = Query(default=20, ge=1, le=100),
        offset: int = Query(default=0, ge=0, le=2147483647),
        actor=Depends(reader),
        session: ProcedureSession = Depends(get_procedures),
    ):
        return await use_case.list_customers(
            search=search,
            active_only=active_only,
            limit=limit,
            offset=offset,
            actor=actor,
            session=session,
        )

    @router.get("/{customer_id}")
    async def get_customer(
        customer_id: int = Path(gt=0, le=9223372036854775807),
        actor=Depends(reader),
        session: ProcedureSession = Depends(get_procedures),
    ):
        return await use_case.get_customer(customer_id=customer_id, actor=actor, session=session)

    @router.post("", status_code=201)
    async def create_customer(
        body: CustomerCreate,
        actor=Depends(writer),
        session: ProcedureSession = Depends(get_procedures),
    ):
        return await use_case.create_customer(body=body, actor=actor, session=session)

    @router.patch("/{customer_id}")
    async def update_customer(
        body: CustomerUpdate,
        customer_id: int = Path(gt=0, le=9223372036854775807),
        actor=Depends(writer),
        session: ProcedureSession = Depends(get_procedures),
    ):
        return await use_case.update_customer(
            body=body, customer_id=customer_id, actor=actor, session=session
        )

    @router.delete("/{customer_id}", status_code=204)
    async def deactivate_customer(
        customer_id: int = Path(gt=0, le=9223372036854775807),
        actor=Depends(writer),
        session: ProcedureSession = Depends(get_procedures),
    ):
        await use_case.deactivate_customer(customer_id=customer_id, actor=actor, session=session)
        return Response(status_code=204)

    return router
