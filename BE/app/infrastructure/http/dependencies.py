"""Gắn session MySQL theo vòng đời mỗi HTTP request."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.identity import IdentityServices
from app.domain.ports.database import ProcedureSession
from app.infrastructure.db.procedures import MySQLProcedures
from app.infrastructure.db.session import get_session


async def get_procedures(session: AsyncSession = Depends(get_session)) -> ProcedureSession:
    return MySQLProcedures(session)


def get_identity(request: Request) -> IdentityServices:
    return request.app.state.identity


Identity = Annotated[IdentityServices, Depends(get_identity)]
