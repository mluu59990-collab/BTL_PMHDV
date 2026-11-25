"""Giữ toàn bộ truy cập DB của ứng dụng qua thủ tục và kiểm tra hợp đồng CALL."""

import ast
import re
from pathlib import Path

import pytest

from application.infrastructure.db.thu_tuc import procedure_statement

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "statement",
    [
        "SELECT * FROM ho_so",
        "UPDATE ho_so SET status='ACTIVE'",
        "CALL sp_record_get(:entity,:id,:lock); DELETE FROM ho_so",
        "CALL sp_record_get('products',1,false)",
        "CALL sp_record_get(:id);",
    ],
)
def test_adapters_reject_inline_sql(statement):
    with pytest.raises(ValueError, match="CALL stored procedure"):
        procedure_statement(statement)


def test_no_inline_business_sql_in_application():
    errors = []
    for path in (ROOT / "BE/application").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and re.match(r"\s*(SELECT|INSERT|UPDATE|DELETE|REPLACE|DO)\s+", node.value, re.I)
            ):
                errors.append(f"{path.relative_to(ROOT)}:{node.lineno}")
    assert not errors, "SQL trực tiếp còn trong ứng dụng: " + ", ".join(errors)


def test_every_call_has_a_defined_procedure_with_matching_arity():
    definitions = {}
    for path in (ROOT / "sql").glob("*.sql"):
        if any(word in path.stem for word in ("cleanup", "rename", "upgrade", "staff_roles")):
            continue
        for match in re.finditer(
            r"CREATE PROCEDURE\s+(\w+)\s*\((.*?)\)\s*BEGIN", path.read_text(), re.S | re.I
        ):
            definitions[match[1]] = len(re.findall(r"\b(?:IN|OUT|INOUT)\s+\w+", match[2], re.I))
    calls = 0
    for path in (ROOT / "BE/application").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
                continue
            match = re.fullmatch(r"CALL\s+(sp_\w+)\((.*?)\)", node.value, re.S | re.I)
            if not match:
                continue
            statement = procedure_statement(node.value)
            name = match[1]
            assert name in definitions, f"Chưa định nghĩa {name}, {path}:{node.lineno}"
            assert len(re.findall(r":\w+", match[2])) == definitions[name], name
            assert set(statement.compile().params) == set(re.findall(r":(\w+)", match[2]))
            calls += 1
    assert calls > 0


def test_schema_has_23_tables_and_no_file_or_counter():
    definitions = {}
    for path in (ROOT / "sql").glob("*.sql"):
        for match in re.finditer(
            r"CREATE TABLE IF NOT EXISTS\s+`?(\w+)`?\s*\((.*?)\)\s*ENGINE",
            path.read_text(),
            re.S | re.I,
        ):
            definitions[match[1]] = match[2]
    assert len(definitions) == 23
    assert "bo_dem_chung_tu" not in definitions
    assert "tep_dinh_kem" not in definitions
    for table in (
        "san_pham",
        "don_mua_hang",
        "theo_doi_mua_hang",
        "doi_tac",
        "thong_tin_xuat_hoa_don",
        "hop_dong",
        "to_khai_hai_quan",
        "hoa_don",
    ):
        assert re.search(r"id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY", definitions[table])
