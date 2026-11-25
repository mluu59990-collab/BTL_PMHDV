# Bộ request hiện tại — 23 bảng

Import `Logistics-23-bang.postman_collection.json` vào Postman. Bộ này có 90 request, sinh từ OpenAPI của BE; body minh họa đã kiểm tra bằng model Pydantic.

1. Collection → Variables: đặt `username`, `password` bằng tài khoản thật ở máy bạn. Không commit các giá trị này.
2. Gửi `POST /auth/login`. Script sau response lưu access/refresh token vào biến local của collection.
3. Các request sau kế thừa Bearer token. Thay ID trong biến và body theo response thật.
4. Đi theo khách hàng → sản phẩm → đơn mua/báo giá → vận chuyển/kho → tiền → chứng từ. Không chạy cả collection một lượt vào DB thật.
5. Khi token hết hạn, gửi `/auth/refresh`; nếu refresh cũng hết hạn thì đăng nhập lại.

Các request cập nhật trạng thái cần đúng bước nghiệp vụ; body mẫu không thay thế dữ liệu đã tạo. Mỗi lần ghi thu/hoàn mới phải dùng `reference_code` mới. Mẫu cùng mã/cùng nội dung chỉ trả lại giao dịch cũ.

[Hướng dẫn API và file xử lý](../../docs/TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md) · [Luồng chính](../../docs/LUONG_HE_THONG.md).

Luồng nghiệp vụ đã được kiểm thử bằng runner HTTP/MySQL trong `BE/tests/check_workflow.py`. Bộ Postman này được kiểm tra cấu trúc và body; không tuyên bố đã chạy toàn bộ 90 request trên DB thật.
