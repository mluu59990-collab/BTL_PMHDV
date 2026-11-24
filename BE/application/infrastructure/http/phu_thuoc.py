"""Gắn session MySQL theo vòng đời mỗi HTTP request."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from application.application.services.danh_tinh import IdentityServices
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.db.phien_ket_noi import get_session
from application.infrastructure.db.thu_tuc import MySQLProcedures


async def get_procedures(session: AsyncSession = Depends(get_session)) -> ProcedureSession:
    return MySQLProcedures(session)


def get_identity(request: Request) -> IdentityServices:
    return request.app.state.identity


Identity = Annotated[IdentityServices, Depends(get_identity)]
