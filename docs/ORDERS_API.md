# Đặt mua rồi vận chuyển

1. Tạo khách và sản phẩm có HS.
2. POST `/purchasing/orders` tạo đơn mua nháp với khách và các mặt hàng.
3. PUT `/purchasing/orders/{purchase_id}/quote` lưu tỷ giá, phí mua hộ và phí vận chuyển.
4. PATCH `/purchasing/orders/{purchase_id}/status`: `SUBMITTED` rồi `PURCHASED`.
5. POST `/purchasing/orders/{purchase_id}/tracking` ghi mã shop.
6. POST `/purchasing/orders/{purchase_id}/shipment` tạo một chuyến, body gồm `recipient_name`, `recipient_phone`, `recipient_address`.
7. PATCH `/orders/{order_id}/status` sang `CONFIRMED`; tiếp tục đóng kiện và vận chuyển.
8. Ghi đủ tiền toàn bộ đơn mua. PATCH trạng thái đơn mua sang `COMPLETED` sau khi giao đủ hàng và có các mốc kho CN/VN.

Mỗi đơn mua tối đa một đơn vận chuyển. `purchase_id` là ID đơn mua, `order_id` là ID đơn vận chuyển; không coi hai số này luôn giống nhau. Đơn vận chuyển độc lập vẫn tạo được qua POST `/orders`.

SALE xử lý đơn của khách mình; ADMIN/MANAGER có phạm vi toàn hệ thống. [Từng API và body](TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md) · [Luồng có sơ đồ](LUONG_HE_THONG.md).
