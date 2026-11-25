# Thu/hoàn và số tiền còn thiếu của đơn

Dùng token ADMIN hoặc MANAGER để thu/hoàn. SALE xem được số tiền của khách mình.

1. Báo giá đơn mua trước khi thu tiền: tiền hàng quy đổi + phí mua hộ + phí vận chuyển.
2. GET `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/payment-summary` để xem tổng và số còn thiếu.
3. POST `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/payments`:

```json
{"amount":"17600000","method":"BANK_TRANSFER","reference_code":"THU-PO-001"}
```

4. Khi hoàn, POST cùng cấu trúc body đến `/purchasing/orders/{purchase_id}/refunds`, dùng mã tham chiếu mới. Không hoàn quá số đã thu trừ số đã hoàn.
5. GET lại summary: `total_due`, `total_paid`, `total_refunded`, `net_paid`, `amount_due`, `refund_due`, `payment_status`.
6. Chỉ hoàn tất đơn mua khi `amount_due=0`, `refund_due=0` và đủ các điều kiện giao hàng/tracking.

Đơn vận chuyển độc lập vẫn dùng POST `/payments`, `/payments/refunds` với thêm `order_id`. Nếu đơn vận chuyển đã gắn đơn mua, BE tự ghi tiền vào đơn mua và kiểm tra toàn bộ tiền hàng/phí. Không cộng tiền hai lần.

`reference_code` giống nhau và cùng nội dung trả HTTP 200 (bản ghi cũ); giao dịch mới trả 201; cùng mã khác nội dung trả 409. Tiền lưu bằng DECIMAL, không dùng float. GET `/payments?purchase_id=1` xem sổ của một đơn mua.

Không còn hạn mức, duyệt nợ, phân bổ tiền/hóa đơn hay đối soát. Hóa đơn là chứng từ; tạo hóa đơn không đồng nghĩa khách đã trả tiền. Dữ liệu cũ đã COMPLETED được giữ nguyên lịch sử, API vẫn báo còn thiếu nếu trước đó mới thu cước.
