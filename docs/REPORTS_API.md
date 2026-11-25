# Báo cáo vận hành cơ bản

ADMIN/MANAGER gọi qua Gateway `http://127.0.0.1:8000`, kèm Bearer token:

| API GET | Nội dung |
|---|---|
| `/reports/orders` | Đếm đơn vận chuyển theo trạng thái |
| `/reports/warehouses` | Số kiện đang ở kho và tổng cân nặng; gồm kho rỗng |
| `/reports/payments?date_from=2026-01-01T00:00:00Z&date_to=2027-01-01T00:00:00Z` | Số lần thu/hoàn, tổng thu, tổng hoàn và thu ròng |

Kỳ báo cáo tiền tính từ thời điểm bắt đầu (bao gồm) tới trước thời điểm kết thúc. Số liệu từ sổ `thanh_toan`, không phải tổng giá trị hóa đơn.

[Toàn bộ API hiện tại](TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md).
