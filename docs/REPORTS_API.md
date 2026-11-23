# Báo cáo vận hành

Gọi qua Gateway `http://127.0.0.1:8000` bằng Bearer access token. Ba request dùng GET và không cần body.

| Endpoint | Quyền | Kết quả |
|---|---|---|
| `/reports/orders` | ADMIN, WAREHOUSE, ACCOUNTANT | Tổng đơn và số đơn theo từng trạng thái hiện tại, gồm cả trạng thái có 0 đơn. |
| `/reports/warehouses` | ADMIN, WAREHOUSE | Số kiện đang nằm trong từng kho và tổng cân nặng kg. Kho rỗng vẫn xuất hiện. |
| `/reports/payments` | ADMIN, ACCOUNTANT | Số phiếu thu/hoàn, tổng đã thu, tổng đã hoàn và thu ròng theo kỳ. |

Ví dụ kỳ tháng 11 theo giờ Việt Nam:

```text
GET http://127.0.0.1:8000/reports/payments?date_from=2026-11-01T00:00:00%2B07:00&date_to=2026-12-01T00:00:00%2B07:00
```

Cả hai mốc đều bắt buộc và phải có múi giờ. Kỳ tính từ `date_from` (bao gồm)
đến `date_to` (không bao gồm). API trả mốc theo UTC và trả tiền dưới dạng chuỗi
số thập phân, ví dụ `"150000.00"`. Thu ròng có thể âm nếu kỳ này hoàn nhiều hơn thu.

Database hiện có chỉ cần chạy lại `sql/cms_logistics_procedures.sql` cho API tài
khoản và chạy `sql/cms_logistics_reports.sql` cho API báo cáo.
