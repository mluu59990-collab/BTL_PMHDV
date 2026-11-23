"""Quyền truy cập và thực thi procedure dùng chung cho kho và kiện."""

from typing import Annotated

from fastapi import Depends, HTTPException, Path

from app.domain.ports.database import ProcedureSession
from app.infrastructure.http.auth import current_user
from app.infrastructure.http.dependencies import get_procedures

ResourceID = Annotated[int, Path(gt=0, le=9223372036854775807)]


async def reader(user: Annotated[dict, Depends(current_user)]):
    if user["role"] not in ("ADMIN", "WAREHOUSE", "SALE", "CUSTOMER"):
        raise HTTPException(403, "Không có quyền xem kho/kiện hàng")
    return user


Session = Annotated[ProcedureSession, Depends(get_procedures)]
Reader = Annotated[dict, Depends(reader)]
