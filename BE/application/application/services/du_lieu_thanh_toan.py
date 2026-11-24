"""Chuẩn hóa tiền, thời gian và cờ replay trong kết quả thanh toán."""

from datetime import datetime, timezone
from decimal import Decimal


def payment_row(row):
    result = dict(row)
    for key, value in result.items():
        if isinstance(value, Decimal):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.replace(tzinfo=timezone.utc).isoformat()
    if "replayed" in result:
        result["replayed"] = bool(result["replayed"])
    return result
