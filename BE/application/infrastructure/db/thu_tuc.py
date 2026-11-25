"""Adapter SQLAlchemy cho hợp đồng ProcedureSession."""

import re

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.elements import TextClause

from application.domain.ngoai_le import ProcedureError, ProcedureIntegrityError

_PROCEDURE_CALL = re.compile(
    "CALL\\s+[A-Za-z_][A-Za-z0-9_]*\\s*\\(\\s*(?::[A-Za-z_][A-Za-z0-9_]*\\s*(?:,\\s*:[A-Za-z_][A-Za-z0-9_]*\\s*)*)?\\)",
    re.IGNORECASE,
)


def procedure_statement(statement: str) -> TextClause:
    """Chỉ CALL thủ tục cố định với bind params, không cho SQL tùy ý."""
    if not _PROCEDURE_CALL.fullmatch(statement.strip()):
        raise ValueError("Truy cập DB chỉ được dùng CALL stored procedure có tham số")
    return text(statement)


class MySQLProcedures:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def call(self, statement: str, params: dict | None = None):
        try:
            return await self.session.execute(procedure_statement(statement), params)
        except IntegrityError as exc:
            raise ProcedureIntegrityError(exc.orig.args) from exc
        except DBAPIError as exc:
            raise ProcedureError(exc.orig.args) from exc

    async def commit(self) -> None:
        try:
            await self.session.commit()
        except IntegrityError as exc:
            raise ProcedureIntegrityError(exc.orig.args) from exc
        except DBAPIError as exc:
            raise ProcedureError(exc.orig.args) from exc

    async def rollback(self) -> None:
        await self.session.rollback()
