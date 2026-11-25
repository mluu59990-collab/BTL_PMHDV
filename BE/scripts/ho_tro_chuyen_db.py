"""Đọc script MySQL và sao lưu dữ liệu phục vụ migration quản trị."""

import base64
import json
import os
from datetime import date, datetime, timezone
from decimal import Decimal


def statements(path):
    delimiter, buffer = ";", ""
    for line in path.read_text().splitlines():
        if line.strip().upper().startswith("DELIMITER "):
            delimiter = line.strip().split()[1]
            continue
        if not line.strip() or line.lstrip().startswith("--"):
            continue
        buffer += line + "\n"
        if buffer.rstrip().endswith(delimiter):
            statement = buffer.rstrip()[: -len(delimiter)].strip()
            buffer = ""
            if not statement.upper().startswith("USE "):
                yield statement
    if buffer.strip():
        raise ValueError(f"SQL chưa kết thúc: {path.name}")


def backup_value(value):
    if isinstance(value, bytes):
        return {"$bytes": base64.b64encode(value).decode()}
    if isinstance(value, (datetime, date)):
        return {"$datetime": value.isoformat()}
    if isinstance(value, Decimal):
        return {"$decimal": str(value)}
    raise TypeError(type(value).__name__)


async def snapshot(connection):
    tables = (
        (await connection.exec_driver_sql("SHOW FULL TABLES WHERE Table_type='BASE TABLE'"))
        .scalars()
        .all()
    )
    result = {"tables": {}, "procedures": {}}
    for name in tables:
        result["tables"][name] = {
            "ddl": (await connection.exec_driver_sql(f"SHOW CREATE TABLE `{name}`")).one()[1],
            "rows": [
                dict(r)
                for r in (await connection.exec_driver_sql(f"SELECT * FROM `{name}`")).mappings()
            ],
        }
    names = (
        (
            await connection.exec_driver_sql(
                "SELECT ROUTINE_NAME FROM information_schema.ROUTINES "
                "WHERE ROUTINE_SCHEMA=DATABASE() AND ROUTINE_TYPE='PROCEDURE'"
            )
        )
        .scalars()
        .all()
    )
    for name in names:
        result["procedures"][name] = (
            await connection.exec_driver_sql(f"SHOW CREATE PROCEDURE `{name}`")
        ).one()[2]
    return result


def save_backup(data, folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = "before_table_split_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f") + ".json"
    path = folder / name
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as output:
        json.dump(data, output, ensure_ascii=False, default=backup_value, indent=2)
    return path
