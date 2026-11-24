"""Xuất bảng XLSX tối giản. Ô là văn bản để giữ mã và tránh công thức do dữ liệu nhập."""

from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from fastapi import Response

from application.domain.ngoai_le import UseCaseError

SHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT = "http://schemas.openxmlformats.org/package/2006/content-types"
MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
EXPORT_LIMIT = 5000


def _xml(tag, ns, children):
    node = ET.Element(tag, {"xmlns": ns})
    for name, attributes in children:
        ET.SubElement(node, name, attributes)
    return node


def spreadsheet(rows, columns, filename):
    if len(rows) > EXPORT_LIMIT:
        raise UseCaseError(422, "Kết quả xuất vượt 5000 hồ sơ. Hãy lọc lại dữ liệu.")
    sheet = ET.Element("worksheet", {"xmlns": SHEET})
    data_node = ET.SubElement(sheet, "sheetData")
    header = [title for title, _ in columns]
    lines = [header, *[[get(row) for _, get in columns] for row in rows]]
    for line in lines:
        row_node = ET.SubElement(data_node, "row")
        for value in line:
            cell = ET.SubElement(row_node, "c", {"t": "inlineStr"})
            inline = ET.SubElement(cell, "is")
            text = ET.SubElement(inline, "t", {"xml:space": "preserve"})
            text.text = (
                ""
                if value is None
                else "".join(
                    c
                    for c in str(value)
                    if c in "\t\n\r" or (ord(c) >= 32 and c not in "\ufffe\uffff")
                )
            )
    workbook = ET.Element("workbook", {"xmlns": SHEET, "xmlns:r": REL})
    ET.SubElement(
        ET.SubElement(workbook, "sheets"),
        "sheet",
        {"name": "Dữ liệu", "sheetId": "1", "r:id": "rId1"},
    )
    xml_files = {
        "[Content_Types].xml": _xml(
            "Types",
            CONTENT,
            [
                (
                    "Default",
                    {
                        "Extension": "rels",
                        "ContentType": "application/vnd.openxmlformats-package.relationships+xml",
                    },
                ),
                ("Default", {"Extension": "xml", "ContentType": "application/xml"}),
                (
                    "Override",
                    {
                        "PartName": "/xl/workbook.xml",
                        "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml",
                    },
                ),
                (
                    "Override",
                    {
                        "PartName": "/xl/worksheets/sheet1.xml",
                        "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml",
                    },
                ),
            ],
        ),
        "_rels/.rels": _xml(
            "Relationships",
            PACKAGE_REL,
            [
                (
                    "Relationship",
                    {"Id": "rId1", "Type": f"{REL}/officeDocument", "Target": "xl/workbook.xml"},
                ),
            ],
        ),
        "xl/_rels/workbook.xml.rels": _xml(
            "Relationships",
            PACKAGE_REL,
            [
                (
                    "Relationship",
                    {"Id": "rId1", "Type": f"{REL}/worksheet", "Target": "worksheets/sheet1.xml"},
                ),
            ],
        ),
        "xl/workbook.xml": workbook,
        "xl/worksheets/sheet1.xml": sheet,
    }
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for path, root in xml_files.items():
            archive.writestr(path, ET.tostring(root, encoding="utf-8", xml_declaration=True))
    return Response(
        buffer.getvalue(),
        media_type=MIME,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
        },
    )


def record_columns(keys):
    return [
        ("Mã", lambda row: row["code"]),
        ("Trạng thái", lambda row: row["status"]),
        ("Khách hàng", lambda row: row["customer_id"]),
        *[(title, lambda row, key=key: row["data"].get(key)) for title, key in keys],
    ]
