# API cms_logistics

Danh sách endpoint và hướng dẫn hiện tại tại [README](../README.md#api-hiện-tại).

Bản này giữ 10 bảng tiếng Việt, cung cấp auth, quản trị quyền, khách hàng, đơn vận chuyển, kho, kiện, lịch sử và ghi nhận thu/hoàn phí.
Không còn API tỷ giá hoặc bảng phí. Không dùng tiền tố `/api/v1`.

Chi tiết: [Khách hàng](CUSTOMERS_API.md), [Đơn vận chuyển](ORDERS_API.md).

[Kho/kiện/vận chuyển](FULFILLMENT_API.md).

[Thu/hoàn phí](PAYMENTS_API.md).

## Hồ sơ cá nhân

Cả hai request cần Bearer access token.

- `PATCH /auth/me` với `{"full_name":"Nguyễn Văn An","email":"an@example.com","phone":"0901234567"}`.
  Gửi trường cần sửa. Gửi `null` để xóa email hoặc số điện thoại. Trả 200 kèm hồ sơ,
  hoặc 409 nếu email đã dùng. `GET /auth/me` cũng trả email và số điện thoại.
- `POST /auth/change-password` với `{"current_password":"mat-khau-cu","new_password":"mat-khau-moi"}`.
  Trả 204 khi thành công và thu hồi mọi refresh token của tài khoản. Access token đã
  cấp còn hiệu lực đến khi hết hạn. Mật khẩu hiện tại sai trả 401.
