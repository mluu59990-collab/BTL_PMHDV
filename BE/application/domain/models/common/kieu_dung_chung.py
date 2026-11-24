"""Kiểu dữ liệu dùng chung cho ba phân hệ CMS."""

from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Code = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_upper=True, pattern=r"^[A-Z0-9][A-Z0-9_.\-/]{0,99}$"
    ),
]
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=250)]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Amount = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=2, allow_inf_nan=False)]
Rate = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=6, allow_inf_nan=False)]
Percent = Annotated[Decimal, Field(ge=0, le=100, decimal_places=4, allow_inf_nan=False)]
Quantity = Annotated[int, Field(strict=True, gt=0, le=1_000_000)]
PageSize = Annotated[int, Field(ge=1, le=100)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AttachmentInput(Input):
    file_name: Annotated[
        str, StringConstraints(strip_whitespace=True, pattern=r"^[^/\\\r\n]{1,180}$")
    ]
    media_type: Literal["application/pdf", "image/jpeg", "image/png", "application/octet-stream"]
    content_base64: str = Field(min_length=4, max_length=699_052)
