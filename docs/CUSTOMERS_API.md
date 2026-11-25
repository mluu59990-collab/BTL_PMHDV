# Khách hàng

Nhân viên SALE tự thêm khách và chỉ xem/sửa khách do mình phụ trách. ADMIN/MANAGER quản lý toàn bộ. Khách không có tài khoản đăng nhập, không có `user_id` liên kết.

POST `http://127.0.0.1:8000/customers`:

```json
{"name":"Nguyễn Văn An","phone":"0901234567","address":"Hà Nội","email":"an@example.com"}
```

Dùng Bearer token SALE, hệ thống tự gán SALE phụ trách. Lấy `id` trả về làm `customer_id` khi tạo sản phẩm và đơn mua. `sale_id` là ID nhân viên phụ trách, khác ID hồ sơ khách. ADMIN/MANAGER có thể đổi SALE phụ trách.

GET `/customers`, GET `/customers/{customer_id}`, PATCH `/customers/{customer_id}` và DELETE `/customers/{customer_id}` phục vụ xem/sửa/ngừng hoạt động. Ngừng hoạt động không xóa lịch sử đơn.

[Toàn bộ body, quyền và file xử lý](TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md).
