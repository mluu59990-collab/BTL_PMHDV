"""Luồng đơn mua đơn giản; QUOTED chỉ được tạo qua API báo giá."""

FLOW = {
    "DRAFT": {"CANCELLED"},
    "QUOTED": {"SUBMITTED", "CANCELLED"},
    "SUBMITTED": {"PURCHASED", "CANCELLED"},
    "PURCHASED": {"COMPLETED"},
}
