# Toàn bộ chức năng, API và luồng code — bản 23 bảng

Danh sách được đối chiếu với OpenAPI của BE: **90 API**. URL qua Gateway là `http://127.0.0.1:8000`; BE nội bộ là cổng 8001 và yêu cầu khóa Gateway. Gọi Postman qua cổng 8000.

[Đọc quy trình từ đầu](LUONG_HE_THONG.md) · [23 bảng và quan hệ](SCHEMA_CSDL.md)

Trừ login và refresh, gửi `Authorization: Bearer <access_token>`. Đăng ký cần token ADMIN/MANAGER. ID trong ví dụ chỉ minh họa: thay bằng ID thật từ response trước đó; không mặc định mọi ID bằng 1. Đơn vị tính, nhóm hàng và đóng gói nhập trực tiếp trên sản phẩm; mã xuất xứ gồm hai chữ cái, ví dụ CN hoặc VN.

Các body mẫu qua kiểm tra model Pydantic. Trạng thái và các quan hệ vẫn phải đúng dữ liệu thực tế. Mã tham chiếu thu/hoàn phải đổi khi ghi một giao dịch mới. GET và DELETE không cần body.

## Danh mục API

| Phương thức | Đường dẫn qua Gateway |
|---|---|
| GET | `http://127.0.0.1:8000/health` |
| POST | `http://127.0.0.1:8000/auth/register` |
| POST | `http://127.0.0.1:8000/auth/login` |
| POST | `http://127.0.0.1:8000/auth/refresh` |
| POST | `http://127.0.0.1:8000/auth/logout` |
| GET | `http://127.0.0.1:8000/auth/me` |
| PATCH | `http://127.0.0.1:8000/auth/me` |
| POST | `http://127.0.0.1:8000/auth/change-password` |
| GET | `http://127.0.0.1:8000/auth/permissions` |
| GET | `http://127.0.0.1:8000/users` |
| PATCH | `http://127.0.0.1:8000/users/{user_id}/access` |
| GET | `http://127.0.0.1:8000/customers` |
| GET | `http://127.0.0.1:8000/customers/{customer_id}` |
| POST | `http://127.0.0.1:8000/customers` |
| PATCH | `http://127.0.0.1:8000/customers/{customer_id}` |
| DELETE | `http://127.0.0.1:8000/customers/{customer_id}` |
| POST | `http://127.0.0.1:8000/orders` |
| GET | `http://127.0.0.1:8000/orders` |
| GET | `http://127.0.0.1:8000/orders/{order_id}` |
| PATCH | `http://127.0.0.1:8000/orders/{order_id}` |
| PATCH | `http://127.0.0.1:8000/orders/{order_id}/status` |
| GET | `http://127.0.0.1:8000/warehouses` |
| GET | `http://127.0.0.1:8000/warehouses/{warehouse_id}` |
| POST | `http://127.0.0.1:8000/packages` |
| GET | `http://127.0.0.1:8000/packages` |
| GET | `http://127.0.0.1:8000/packages/{package_id}` |
| PATCH | `http://127.0.0.1:8000/packages/{package_id}` |
| PATCH | `http://127.0.0.1:8000/packages/{package_id}/status` |
| GET | `http://127.0.0.1:8000/packages/{package_id}/history` |
| POST | `http://127.0.0.1:8000/payments` |
| POST | `http://127.0.0.1:8000/payments/refunds` |
| GET | `http://127.0.0.1:8000/payments` |
| GET | `http://127.0.0.1:8000/payments/{payment_id}` |
| GET | `http://127.0.0.1:8000/orders/{order_id}/payment-summary` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/payment-summary` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/payments` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/refunds` |
| GET | `http://127.0.0.1:8000/reports/orders` |
| GET | `http://127.0.0.1:8000/reports/warehouses` |
| GET | `http://127.0.0.1:8000/reports/payments` |
| GET | `http://127.0.0.1:8000/catalog/products` |
| GET | `http://127.0.0.1:8000/catalog/products/export` |
| POST | `http://127.0.0.1:8000/catalog/products` |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}` |
| PUT | `http://127.0.0.1:8000/catalog/products/{record_id}` |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/history` |
| POST | `http://127.0.0.1:8000/purchasing/orders` |
| GET | `http://127.0.0.1:8000/purchasing/orders` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}` |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}` |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}/quote` |
| PATCH | `http://127.0.0.1:8000/purchasing/orders/{order_id}/status` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/history` |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment` |
| GET | `http://127.0.0.1:8000/documents/partners` |
| POST | `http://127.0.0.1:8000/documents/partners` |
| GET | `http://127.0.0.1:8000/documents/partners/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/partners/{record_id}` |
| DELETE | `http://127.0.0.1:8000/documents/partners/{record_id}` |
| GET | `http://127.0.0.1:8000/documents/invoice-customers` |
| POST | `http://127.0.0.1:8000/documents/invoice-customers` |
| GET | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}` |
| DELETE | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}` |
| GET | `http://127.0.0.1:8000/documents/customs-entries` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/export` |
| POST | `http://127.0.0.1:8000/documents/customs-entries` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/customs-entries/{record_id}` |
| GET | `http://127.0.0.1:8000/documents/contracts` |
| GET | `http://127.0.0.1:8000/documents/contracts/export` |
| POST | `http://127.0.0.1:8000/documents/contracts` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/contracts/{record_id}` |
| PATCH | `http://127.0.0.1:8000/documents/contracts/{record_id}/status` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/print` |
| GET | `http://127.0.0.1:8000/documents/invoices` |
| GET | `http://127.0.0.1:8000/documents/invoices/export` |
| POST | `http://127.0.0.1:8000/documents/invoices` |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/invoices/{record_id}` |
| PATCH | `http://127.0.0.1:8000/documents/invoices/{record_id}/status` |
| GET | `http://127.0.0.1:8000/documents/partners/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/history` |

## Báo cáo và hệ thống

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["GET /health"]
 A --> U2["GET /reports/orders"]
 A --> U3["GET /reports/warehouses"]
 A --> U4["GET /reports/payments"]
```

### GET `/health`

URL: `http://127.0.0.1:8000/health`

Quyền tại route: Nhân viên đã đăng nhập. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body: không cần.

Luồng file: [may_chu.py](../BE/application/infrastructure/http/may_chu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_health`.

### GET `/reports/orders`

URL: `http://127.0.0.1:8000/reports/orders`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body: không cần.

Luồng file: [bao_cao.py](../BE/application/infrastructure/http/routes/reports/bao_cao.py) → [bao_cao.py](../BE/application/application/use_cases/reports/bao_cao.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_report_orders`.

### GET `/reports/warehouses`

URL: `http://127.0.0.1:8000/reports/warehouses`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body: không cần.

Luồng file: [bao_cao.py](../BE/application/infrastructure/http/routes/reports/bao_cao.py) → [bao_cao.py](../BE/application/application/use_cases/reports/bao_cao.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_report_warehouses`.

### GET `/reports/payments`

URL: `http://127.0.0.1:8000/reports/payments`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `date_from` (query, bắt buộc); `date_to` (query, bắt buộc).

Body: không cần.

Luồng file: [bao_cao.py](../BE/application/infrastructure/http/routes/reports/bao_cao.py) → [bao_cao.py](../BE/application/application/use_cases/reports/bao_cao.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_report_payments`.


## Tài khoản

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["POST /auth/register"]
 A --> U2["POST /auth/login"]
 A --> U3["POST /auth/refresh"]
 A --> U4["POST /auth/logout"]
 A --> U5["GET /auth/me"]
 A --> U6["PATCH /auth/me"]
 A --> U7["POST /auth/change-password"]
 A --> U8["GET /auth/permissions"]
 A --> U9["GET /users"]
 A --> U10["PATCH /users/{user_id}/access"]
```

### POST `/auth/register`

URL: `http://127.0.0.1:8000/auth/register`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "role": "SALE",
  "username": "sale_demo",
  "password": "Demo@123456",
  "full_name": "Nhân viên SALE Demo",
  "email": "sale.demo@example.com",
  "phone": "0901234567"
}
```

Luồng file: [dang_ky.py](../BE/application/infrastructure/http/routes/accounts/dang_ky.py) → [dang_ky.py](../BE/application/application/use_cases/accounts/dang_ky.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dang_ky.py](../BE/application/domain/models/accounts/dang_ky.py).

Thủ tục liên quan: `sp_register_user`.

### POST `/auth/login`

URL: `http://127.0.0.1:8000/auth/login`

Quyền tại route: Công khai. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "username": "sale_demo",
  "password": "Demo@123456"
}
```

Luồng file: [dang_nhap.py](../BE/application/infrastructure/http/routes/accounts/dang_nhap.py) → [dang_nhap.py](../BE/application/application/use_cases/accounts/dang_nhap.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dang_nhap.py](../BE/application/domain/models/accounts/dang_nhap.py).

Thủ tục liên quan: `sp_create_session`, `sp_get_user_for_login`.

### POST `/auth/refresh`

URL: `http://127.0.0.1:8000/auth/refresh`

Quyền tại route: Công khai. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "refresh_token": "DAN_REFRESH_TOKEN_DANG_CON_HAN"
}
```

Luồng file: [lam_moi_phien.py](../BE/application/infrastructure/http/routes/accounts/lam_moi_phien.py) → [lam_moi_phien.py](../BE/application/application/use_cases/accounts/lam_moi_phien.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [lam_moi_phien.py](../BE/application/domain/models/accounts/lam_moi_phien.py).

Thủ tục liên quan: `sp_rotate_refresh`.

### POST `/auth/logout`

URL: `http://127.0.0.1:8000/auth/logout`

Quyền tại route: Nhân viên đã đăng nhập. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "refresh_token": "DAN_REFRESH_TOKEN_DANG_CON_HAN"
}
```

Luồng file: [dang_xuat.py](../BE/application/infrastructure/http/routes/accounts/dang_xuat.py) → [dang_xuat.py](../BE/application/application/use_cases/accounts/dang_xuat.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [lam_moi_phien.py](../BE/application/domain/models/accounts/lam_moi_phien.py).

Thủ tục liên quan: `sp_logout_session`.

### GET `/auth/me`

URL: `http://127.0.0.1:8000/auth/me`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body: không cần.

Luồng file: [ho_so_ca_nhan.py](../BE/application/infrastructure/http/routes/accounts/ho_so_ca_nhan.py) → [ho_so_ca_nhan.py](../BE/application/application/use_cases/accounts/ho_so_ca_nhan.py) → DB adapter gọi stored procedure.

Lưu trữ danh sách/hồ sơ dùng `MySQLCmsStore` và các `sp_record_*`; đọc hồ sơ kiểm tra quyền theo khách hàng.

### PATCH `/auth/me`

URL: `http://127.0.0.1:8000/auth/me`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "full_name": "Nhân viên SALE đã cập nhật",
  "phone": "0901234567"
}
```

Luồng file: [ho_so_ca_nhan.py](../BE/application/infrastructure/http/routes/accounts/ho_so_ca_nhan.py) → [ho_so_ca_nhan.py](../BE/application/application/use_cases/accounts/ho_so_ca_nhan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [ho_so_ca_nhan.py](../BE/application/domain/models/accounts/ho_so_ca_nhan.py).

Thủ tục liên quan: `sp_update_profile`.

### POST `/auth/change-password`

URL: `http://127.0.0.1:8000/auth/change-password`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "current_password": "Demo@123456",
  "new_password": "Demo@654321"
}
```

Luồng file: [ho_so_ca_nhan.py](../BE/application/infrastructure/http/routes/accounts/ho_so_ca_nhan.py) → [ho_so_ca_nhan.py](../BE/application/application/use_cases/accounts/ho_so_ca_nhan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [ho_so_ca_nhan.py](../BE/application/domain/models/accounts/ho_so_ca_nhan.py).

Thủ tục liên quan: `sp_change_password`, `sp_lock_password`.

### GET `/auth/permissions`

URL: `http://127.0.0.1:8000/auth/permissions`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body: không cần.

Luồng file: [ho_so_ca_nhan.py](../BE/application/infrastructure/http/routes/accounts/ho_so_ca_nhan.py) → [ho_so_ca_nhan.py](../BE/application/application/use_cases/accounts/ho_so_ca_nhan.py) → DB adapter gọi stored procedure.

Lưu trữ danh sách/hồ sơ dùng `MySQLCmsStore` và các `sp_record_*`; đọc hồ sơ kiểm tra quyền theo khách hàng.

### GET `/users`

URL: `http://127.0.0.1:8000/users`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [quan_tri_tai_khoan.py](../BE/application/infrastructure/http/routes/accounts/quan_tri_tai_khoan.py) → [quan_tri_tai_khoan.py](../BE/application/application/use_cases/accounts/quan_tri_tai_khoan.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_get_users_page`.

### PATCH `/users/{user_id}/access`

URL: `http://127.0.0.1:8000/users/{user_id}/access`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `user_id` (path, bắt buộc).

Body JSON:

```json
{
  "role": "SALE",
  "status": "ACTIVE"
}
```

Luồng file: [quan_tri_tai_khoan.py](../BE/application/infrastructure/http/routes/accounts/quan_tri_tai_khoan.py) → [quan_tri_tai_khoan.py](../BE/application/application/use_cases/accounts/quan_tri_tai_khoan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [quan_tri_tai_khoan.py](../BE/application/domain/models/accounts/quan_tri_tai_khoan.py).

Thủ tục liên quan: `sp_update_user_access`.


## Khách hàng

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["GET /customers"]
 A --> U2["GET /customers/{customer_id}"]
 A --> U3["POST /customers"]
 A --> U4["PATCH /customers/{customer_id}"]
 A --> U5["DELETE /customers/{customer_id}"]
```

### GET `/customers`

URL: `http://127.0.0.1:8000/customers`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `active_only` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [khach_hang.py](../BE/application/infrastructure/http/routes/customers/khach_hang.py) → [khach_hang.py](../BE/application/application/use_cases/customers/khach_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_list_customers`.

### GET `/customers/{customer_id}`

URL: `http://127.0.0.1:8000/customers/{customer_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `customer_id` (path, bắt buộc).

Body: không cần.

Luồng file: [khach_hang.py](../BE/application/infrastructure/http/routes/customers/khach_hang.py) → [khach_hang.py](../BE/application/application/use_cases/customers/khach_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_get_customer`.

### POST `/customers`

URL: `http://127.0.0.1:8000/customers`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "name": "Nguyễn Văn An",
  "phone": "0901234567",
  "address": "Hà Nội",
  "email": "an.demo@example.com"
}
```

Luồng file: [khach_hang.py](../BE/application/infrastructure/http/routes/customers/khach_hang.py) → [khach_hang.py](../BE/application/application/use_cases/customers/khach_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [khach_hang.py](../BE/application/domain/models/customers/khach_hang.py).

Thủ tục liên quan: `sp_create_customer`.

### PATCH `/customers/{customer_id}`

URL: `http://127.0.0.1:8000/customers/{customer_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `customer_id` (path, bắt buộc).

Body JSON:

```json
{
  "address": "Địa chỉ mới tại Hà Nội"
}
```

Luồng file: [khach_hang.py](../BE/application/infrastructure/http/routes/customers/khach_hang.py) → [khach_hang.py](../BE/application/application/use_cases/customers/khach_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [khach_hang.py](../BE/application/domain/models/customers/khach_hang.py).

Thủ tục liên quan: `sp_update_customer`.

### DELETE `/customers/{customer_id}`

URL: `http://127.0.0.1:8000/customers/{customer_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `customer_id` (path, bắt buộc).

Body: không cần.

Luồng file: [khach_hang.py](../BE/application/infrastructure/http/routes/customers/khach_hang.py) → [khach_hang.py](../BE/application/application/use_cases/customers/khach_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_deactivate_customer`.


## Vận chuyển

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["POST /orders"]
 A --> U2["GET /orders"]
 A --> U3["GET /orders/{order_id}"]
 A --> U4["PATCH /orders/{order_id}"]
 A --> U5["PATCH /orders/{order_id}/status"]
 A --> U6["GET /orders/{order_id}/payment-summary"]
```

### POST `/orders`

URL: `http://127.0.0.1:8000/orders`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "customer_id": 1,
  "recipient_name": "Nguyễn Văn An",
  "recipient_phone": "0901234567",
  "recipient_address": "Hà Nội",
  "items": [
    {
      "name": "Áo thun",
      "quantity": 500
    }
  ],
  "shipping_fee": "80000"
}
```

Luồng file: [don_hang.py](../BE/application/infrastructure/http/routes/orders/don_hang.py) → [don_hang.py](../BE/application/application/use_cases/orders/don_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [don_hang.py](../BE/application/domain/models/orders/don_hang.py).

Thủ tục liên quan: `sp_create_order`, `sp_get_order`, `sp_insert_order_items`, `sp_order_actor`.

### GET `/orders`

URL: `http://127.0.0.1:8000/orders`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `customer_id` (query, tùy chọn); `status` (query, tùy chọn); `search` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [don_hang.py](../BE/application/infrastructure/http/routes/orders/don_hang.py) → [don_hang.py](../BE/application/application/use_cases/orders/don_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_list_orders`, `sp_order_actor`.

### GET `/orders/{order_id}`

URL: `http://127.0.0.1:8000/orders/{order_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body: không cần.

Luồng file: [don_hang.py](../BE/application/infrastructure/http/routes/orders/don_hang.py) → [don_hang.py](../BE/application/application/use_cases/orders/don_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_get_order`, `sp_order_actor`.

### PATCH `/orders/{order_id}`

URL: `http://127.0.0.1:8000/orders/{order_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "note": "Cập nhật ghi chú"
}
```

Luồng file: [don_hang.py](../BE/application/infrastructure/http/routes/orders/don_hang.py) → [don_hang.py](../BE/application/application/use_cases/orders/don_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [don_hang.py](../BE/application/domain/models/orders/don_hang.py).

Thủ tục liên quan: `sp_get_order`, `sp_insert_order_items`, `sp_lock_order`, `sp_order_actor`, `sp_update_order`.

### PATCH `/orders/{order_id}/status`

URL: `http://127.0.0.1:8000/orders/{order_id}/status`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "status": "CONFIRMED"
}
```

Luồng file: [don_hang.py](../BE/application/infrastructure/http/routes/orders/don_hang.py) → [don_hang.py](../BE/application/application/use_cases/orders/don_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [don_hang.py](../BE/application/domain/models/orders/don_hang.py).

Thủ tục liên quan: `sp_get_order`, `sp_lock_order`, `sp_order_actor`, `sp_update_order_status`.

### GET `/orders/{order_id}/payment-summary`

URL: `http://127.0.0.1:8000/orders/{order_id}/payment-summary`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body: không cần.

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_money_actor`, `sp_purchase_amounts`, `sp_purchase_payment_summary`, `sp_shipment_payment_summary`.


## Kho và kiện

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["GET /warehouses"]
 A --> U2["GET /warehouses/{warehouse_id}"]
 A --> U3["POST /packages"]
 A --> U4["GET /packages"]
 A --> U5["GET /packages/{package_id}"]
 A --> U6["PATCH /packages/{package_id}"]
 A --> U7["PATCH /packages/{package_id}/status"]
 A --> U8["GET /packages/{package_id}/history"]
```

### GET `/warehouses`

URL: `http://127.0.0.1:8000/warehouses`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `active_only` (query, tùy chọn); `search` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [kho_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kho_hang.py) → [kho_hang.py](../BE/application/application/use_cases/fulfillment/kho_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_fulfillment_actor`, `sp_list_warehouses`.

### GET `/warehouses/{warehouse_id}`

URL: `http://127.0.0.1:8000/warehouses/{warehouse_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `warehouse_id` (path, bắt buộc).

Body: không cần.

Luồng file: [kho_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kho_hang.py) → [kho_hang.py](../BE/application/application/use_cases/fulfillment/kho_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_fulfillment_actor`, `sp_get_warehouse`.

### POST `/packages`

URL: `http://127.0.0.1:8000/packages`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "order_id": 1,
  "weight_kg": "100.000",
  "length_cm": "100.00",
  "width_cm": "80.00",
  "height_cm": "80.00",
  "items": [
    {
      "order_item_id": 1,
      "quantity": 500
    }
  ]
}
```

Luồng file: [kien_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kien_hang.py) → [kien_hang.py](../BE/application/application/use_cases/fulfillment/kien_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [kien_hang.py](../BE/application/domain/models/fulfillment/kien_hang.py).

Thủ tục liên quan: `sp_allocate_package_items`, `sp_create_package`, `sp_fulfillment_actor`, `sp_get_package`, `sp_lock_fulfillment_order`.

### GET `/packages`

URL: `http://127.0.0.1:8000/packages`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (query, tùy chọn); `warehouse_id` (query, tùy chọn); `status` (query, tùy chọn); `search` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [kien_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kien_hang.py) → [kien_hang.py](../BE/application/application/use_cases/fulfillment/kien_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_fulfillment_actor`, `sp_list_packages`.

### GET `/packages/{package_id}`

URL: `http://127.0.0.1:8000/packages/{package_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `package_id` (path, bắt buộc).

Body: không cần.

Luồng file: [kien_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kien_hang.py) → [kien_hang.py](../BE/application/application/use_cases/fulfillment/kien_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_fulfillment_actor`, `sp_get_package`.

### PATCH `/packages/{package_id}`

URL: `http://127.0.0.1:8000/packages/{package_id}`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `package_id` (path, bắt buộc).

Body JSON:

```json
{
  "weight_kg": "100.000",
  "length_cm": "100.00",
  "width_cm": "80.00",
  "height_cm": "80.00"
}
```

Luồng file: [kien_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kien_hang.py) → [kien_hang.py](../BE/application/application/use_cases/fulfillment/kien_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [kien_hang.py](../BE/application/domain/models/fulfillment/kien_hang.py).

Thủ tục liên quan: `sp_allocate_package_items`, `sp_fulfillment_actor`, `sp_get_package`, `sp_lock_fulfillment_order`, `sp_update_package`.

### PATCH `/packages/{package_id}/status`

URL: `http://127.0.0.1:8000/packages/{package_id}/status`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `package_id` (path, bắt buộc).

Body JSON:

```json
{
  "status": "IN_WAREHOUSE",
  "warehouse_id": 1,
  "note": "Nhập kho Trung Quốc"
}
```

Luồng file: [kien_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kien_hang.py) → [kien_hang.py](../BE/application/application/use_cases/fulfillment/kien_hang.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [kien_hang.py](../BE/application/domain/models/fulfillment/kien_hang.py).

Thủ tục liên quan: `sp_fulfillment_actor`, `sp_get_package`, `sp_lock_fulfillment_order`, `sp_update_package_status`.

### GET `/packages/{package_id}/history`

URL: `http://127.0.0.1:8000/packages/{package_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `package_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [kien_hang.py](../BE/application/infrastructure/http/routes/fulfillment/kien_hang.py) → [kien_hang.py](../BE/application/application/use_cases/fulfillment/kien_hang.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_fulfillment_actor`, `sp_package_history`.


## Thu hoàn

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["POST /payments"]
 A --> U2["POST /payments/refunds"]
 A --> U3["GET /payments"]
 A --> U4["GET /payments/{payment_id}"]
```

### POST `/payments`

URL: `http://127.0.0.1:8000/payments`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "order_id": 1,
  "amount": "80000",
  "method": "BANK_TRANSFER",
  "reference_code": "GD-CUOC-DEMO-001"
}
```

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [thanh_toan.py](../BE/application/domain/models/finance/thanh_toan.py).

Thủ tục liên quan: `sp_money_actor`, `sp_purchase_amounts`, `sp_record_money`, `sp_record_shipment_payment`.

### POST `/payments/refunds`

URL: `http://127.0.0.1:8000/payments/refunds`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "order_id": 1,
  "amount": "80000",
  "method": "BANK_TRANSFER",
  "reference_code": "GD-CUOC-DEMO-001"
}
```

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [thanh_toan.py](../BE/application/domain/models/finance/thanh_toan.py).

Thủ tục liên quan: `sp_money_actor`, `sp_purchase_amounts`, `sp_record_money`, `sp_record_shipment_payment`.

### GET `/payments`

URL: `http://127.0.0.1:8000/payments`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (query, tùy chọn); `purchase_id` (query, tùy chọn); `transaction_type` (query, tùy chọn); `method` (query, tùy chọn); `date_from` (query, tùy chọn); `date_to` (query, tùy chọn); `search` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_list_money_entries`, `sp_money_actor`.

### GET `/payments/{payment_id}`

URL: `http://127.0.0.1:8000/payments/{payment_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `payment_id` (path, bắt buộc).

Body: không cần.

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_get_money_entry`, `sp_money_actor`.


## Đặt mua và thanh toán

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["GET /purchasing/orders/{purchase_id}/payment-summary"]
 A --> U2["POST /purchasing/orders/{purchase_id}/payments"]
 A --> U3["POST /purchasing/orders/{purchase_id}/refunds"]
 A --> U4["POST /purchasing/orders"]
 A --> U5["GET /purchasing/orders"]
 A --> U6["GET /purchasing/orders/{order_id}"]
 A --> U7["PUT /purchasing/orders/{order_id}"]
 A --> U8["PUT /purchasing/orders/{order_id}/quote"]
 A --> U9["PATCH /purchasing/orders/{order_id}/status"]
 A --> U10["GET /purchasing/orders/{order_id}/history"]
 A --> U11["PUT /purchasing/orders/{order_id}/shipment"]
 A --> U12["POST /purchasing/orders/{order_id}/tracking"]
 A --> U13["GET /purchasing/orders/{order_id}/tracking"]
 A --> U14["POST /purchasing/orders/{order_id}/shipment"]
```

### GET `/purchasing/orders/{purchase_id}/payment-summary`

URL: `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/payment-summary`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `purchase_id` (path, bắt buộc).

Body: không cần.

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_money_actor`, `sp_purchase_amounts`, `sp_purchase_payment_summary`.

### POST `/purchasing/orders/{purchase_id}/payments`

URL: `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/payments`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `purchase_id` (path, bắt buộc).

Body JSON:

```json
{
  "amount": "17600000",
  "method": "BANK_TRANSFER",
  "reference_code": "THU-DEMO-001"
}
```

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [thanh_toan.py](../BE/application/domain/models/finance/thanh_toan.py).

Thủ tục liên quan: `sp_money_actor`, `sp_purchase_amounts`, `sp_record_money`, `sp_record_purchase_payment`.

### POST `/purchasing/orders/{purchase_id}/refunds`

URL: `http://127.0.0.1:8000/purchasing/orders/{purchase_id}/refunds`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `purchase_id` (path, bắt buộc).

Body JSON:

```json
{
  "amount": "17600000",
  "method": "BANK_TRANSFER",
  "reference_code": "THU-DEMO-001"
}
```

Luồng file: [thanh_toan.py](../BE/application/infrastructure/http/routes/finance/thanh_toan.py) → [thanh_toan.py](../BE/application/application/use_cases/finance/thanh_toan.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [thanh_toan.py](../BE/application/domain/models/finance/thanh_toan.py).

Thủ tục liên quan: `sp_money_actor`, `sp_purchase_amounts`, `sp_record_money`, `sp_record_purchase_payment`.

### POST `/purchasing/orders`

URL: `http://127.0.0.1:8000/purchasing/orders`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "items": [
    {
      "name": "Áo thun",
      "quantity": 500,
      "unit_price_cny": "10.00"
    }
  ],
  "customer_id": 1,
  "kind": "ORDER"
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/purchasing/orders`

URL: `http://127.0.0.1:8000/purchasing/orders`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `customer_id` (query, tùy chọn); `status` (query, tùy chọn); `search` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### GET `/purchasing/orders/{order_id}`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body: không cần.

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`, `sp_record_purchase_shipments`, `sp_record_shipment_countries`, `sp_record_shipment_packages`.

### PUT `/purchasing/orders/{order_id}`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "items": [
    {
      "name": "Áo thun",
      "quantity": 500,
      "unit_price_cny": "10.00"
    }
  ]
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### PUT `/purchasing/orders/{order_id}/quote`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/quote`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "cny_to_vnd": "3500",
  "purchasing_fee_vnd": "20000",
  "shipping_fee_vnd": "80000"
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### PATCH `/purchasing/orders/{order_id}/status`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/status`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "status": "SUBMITTED",
  "note": "Khách xác nhận báo giá"
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_business_write`, `sp_money_actor`, `sp_purchase_amounts`, `sp_purchase_payment_summary`, `sp_record_event`, `sp_record_get`, `sp_record_list`, `sp_record_purchase_shipments`, `sp_record_shipment_countries`, `sp_record_shipment_packages`, `sp_record_update`.

### GET `/purchasing/orders/{order_id}/history`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.

### PUT `/purchasing/orders/{order_id}/shipment`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "shipment_id": 1
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_record_event`, `sp_record_get`, `sp_record_link_shipment`, `sp_record_purchase_shipments`, `sp_record_shipment`, `sp_record_shipment_countries`, `sp_record_shipment_packages`.

### POST `/purchasing/orders/{order_id}/tracking`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "tracking_code": "TRACK-DEMO-001",
  "carrier": "Hãng vận chuyển mẫu",
  "status": "Dữ liệu mẫu",
  "occurred_at": "2026-11-24T09:00:00+07:00"
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/purchasing/orders/{order_id}/tracking`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_list`, `sp_record_purchase_shipments`, `sp_record_shipment_countries`, `sp_record_shipment_packages`.

### POST `/purchasing/orders/{order_id}/shipment`

URL: `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `order_id` (path, bắt buộc).

Body JSON:

```json
{
  "recipient_name": "Nguyễn Văn An",
  "recipient_phone": "0901234567",
  "recipient_address": "Hà Nội"
}
```

Luồng file: [dat_mua.py](../BE/application/infrastructure/http/routes/orders/dat_mua.py) → [dat_mua.py](../BE/application/application/use_cases/orders/dat_mua.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [dat_mua.py](../BE/application/domain/models/orders/dat_mua.py).

Thủ tục liên quan: `sp_create_order`, `sp_get_order`, `sp_insert_order_items`, `sp_order_actor`, `sp_record_event`, `sp_record_get`, `sp_record_link_shipment`, `sp_record_purchase_shipments`, `sp_record_shipment_countries`, `sp_record_shipment_packages`.


## Sản phẩm và danh mục

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["GET /catalog/products"]
 A --> U2["GET /catalog/products/export"]
 A --> U3["POST /catalog/products"]
 A --> U4["GET /catalog/products/{record_id}"]
 A --> U5["PUT /catalog/products/{record_id}"]
 A --> U6["GET /catalog/products/{record_id}/history"]
```

### GET `/catalog/products`

URL: `http://127.0.0.1:8000/catalog/products`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `customer_id` (query, tùy chọn); `status` (query, tùy chọn); `category` (query, tùy chọn); `lot_code` (query, tùy chọn); `active_only` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [san_pham.py](../BE/application/infrastructure/http/routes/catalog/san_pham.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### GET `/catalog/products/export`

URL: `http://127.0.0.1:8000/catalog/products/export`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `customer_id` (query, tùy chọn); `status` (query, tùy chọn); `category` (query, tùy chọn); `lot_code` (query, tùy chọn).

Body: không cần.

Luồng file: [san_pham.py](../BE/application/infrastructure/http/routes/catalog/san_pham.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### POST `/catalog/products`

URL: `http://127.0.0.1:8000/catalog/products`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "sku": "SP-DEMO-001",
  "name_vi": "Áo thun",
  "name_en": "T-shirt",
  "hs_code": "61091000",
  "country_code": "CN",
  "unit": "Cái",
  "category": "May mặc",
  "declaration_status": "DECLARED",
  "declared_price_usd": "2.00",
  "customer_id": 1
}
```

Luồng file: [san_pham.py](../BE/application/infrastructure/http/routes/catalog/san_pham.py) → [san_pham.py](../BE/application/application/use_cases/catalog/san_pham.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [san_pham.py](../BE/application/domain/models/catalog/san_pham.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/catalog/products/{record_id}`

URL: `http://127.0.0.1:8000/catalog/products/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [san_pham.py](../BE/application/infrastructure/http/routes/catalog/san_pham.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### PUT `/catalog/products/{record_id}`

URL: `http://127.0.0.1:8000/catalog/products/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "name_vi": "Áo thun",
  "name_en": "T-shirt",
  "hs_code": "61091000",
  "country_code": "CN",
  "unit": "Cái",
  "category": "May mặc",
  "declaration_status": "DECLARED",
  "declared_price_usd": "2.00",
  "active": true
}
```

Luồng file: [san_pham.py](../BE/application/infrastructure/http/routes/catalog/san_pham.py) → [san_pham.py](../BE/application/application/use_cases/catalog/san_pham.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [san_pham.py](../BE/application/domain/models/catalog/san_pham.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### GET `/catalog/products/{record_id}/history`

URL: `http://127.0.0.1:8000/catalog/products/{record_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [duong_dan_ho_so.py](../BE/application/infrastructure/http/duong_dan_ho_so.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.


## Chứng từ

```mermaid
flowchart LR
 A[Nhân viên đăng nhập]
 A --> U1["GET /documents/partners"]
 A --> U2["POST /documents/partners"]
 A --> U3["GET /documents/partners/{record_id}"]
 A --> U4["PUT /documents/partners/{record_id}"]
 A --> U5["DELETE /documents/partners/{record_id}"]
 A --> U6["GET /documents/invoice-customers"]
 A --> U7["POST /documents/invoice-customers"]
 A --> U8["GET /documents/invoice-customers/{record_id}"]
 A --> U9["PUT /documents/invoice-customers/{record_id}"]
 A --> U10["DELETE /documents/invoice-customers/{record_id}"]
 A --> U11["GET /documents/customs-entries"]
 A --> U12["GET /documents/customs-entries/export"]
 A --> U13["POST /documents/customs-entries"]
 A --> U14["GET /documents/customs-entries/{record_id}"]
 A --> U15["PUT /documents/customs-entries/{record_id}"]
 A --> U16["GET /documents/contracts"]
 A --> U17["GET /documents/contracts/export"]
 A --> U18["POST /documents/contracts"]
 A --> U19["GET /documents/contracts/{record_id}"]
 A --> U20["PUT /documents/contracts/{record_id}"]
 A --> U21["PATCH /documents/contracts/{record_id}/status"]
 A --> U22["GET /documents/contracts/{record_id}/print"]
 A --> U23["GET /documents/invoices"]
 A --> U24["GET /documents/invoices/export"]
 A --> U25["POST /documents/invoices"]
 A --> U26["GET /documents/invoices/{record_id}"]
 A --> U27["PUT /documents/invoices/{record_id}"]
 A --> U28["PATCH /documents/invoices/{record_id}/status"]
 A --> U29["GET /documents/partners/{record_id}/history"]
 A --> U30["GET /documents/invoice-customers/{record_id}/history"]
 A --> U31["GET /documents/contracts/{record_id}/history"]
 A --> U32["GET /documents/customs-entries/{record_id}/history"]
 A --> U33["GET /documents/invoices/{record_id}/history"]
```

### GET `/documents/partners`

URL: `http://127.0.0.1:8000/documents/partners`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `kind` (query, tùy chọn); `sale_id` (query, tùy chọn); `active_only` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### POST `/documents/partners`

URL: `http://127.0.0.1:8000/documents/partners`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "code": "XK-DEMO-001",
  "customer_id": 1,
  "name": "Đơn vị xuất khẩu mẫu",
  "partner_type": "EXPORTER",
  "address": "Trung Quốc"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/documents/partners/{record_id}`

URL: `http://127.0.0.1:8000/documents/partners/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### PUT `/documents/partners/{record_id}`

URL: `http://127.0.0.1:8000/documents/partners/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "name": "Hàng mẫu",
  "partner_type": "EXPORTER"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### DELETE `/documents/partners/{record_id}`

URL: `http://127.0.0.1:8000/documents/partners/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### GET `/documents/invoice-customers`

URL: `http://127.0.0.1:8000/documents/invoice-customers`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `customer_id` (query, tùy chọn); `active_only` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### POST `/documents/invoice-customers`

URL: `http://127.0.0.1:8000/documents/invoice-customers`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "code": "KHHD-DEMO-001",
  "customer_id": 1,
  "name": "Công ty khách hàng mẫu",
  "party_type": "COMPANY",
  "tax_code": "0101234567",
  "address": "Hà Nội"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/documents/invoice-customers/{record_id}`

URL: `http://127.0.0.1:8000/documents/invoice-customers/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### PUT `/documents/invoice-customers/{record_id}`

URL: `http://127.0.0.1:8000/documents/invoice-customers/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "name": "Công ty khách hàng mẫu",
  "party_type": "COMPANY",
  "tax_code": "0101234567",
  "address": "Hà Nội",
  "active": true
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### DELETE `/documents/invoice-customers/{record_id}`

URL: `http://127.0.0.1:8000/documents/invoice-customers/{record_id}`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### GET `/documents/customs-entries`

URL: `http://127.0.0.1:8000/documents/customs-entries`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `customer_id` (query, tùy chọn); `lot_code` (query, tùy chọn); `exporter_id` (query, tùy chọn); `importer_id` (query, tùy chọn); `hs_code` (query, tùy chọn); `cleared_from` (query, tùy chọn); `cleared_to` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Lưu trữ danh sách/hồ sơ dùng `MySQLCmsStore` và các `sp_record_*`; đọc hồ sơ kiểm tra quyền theo khách hàng.

### GET `/documents/customs-entries/export`

URL: `http://127.0.0.1:8000/documents/customs-entries/export`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `customer_id` (query, tùy chọn); `lot_code` (query, tùy chọn); `exporter_id` (query, tùy chọn); `importer_id` (query, tùy chọn); `hs_code` (query, tùy chọn); `cleared_from` (query, tùy chọn); `cleared_to` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Lưu trữ danh sách/hồ sơ dùng `MySQLCmsStore` và các `sp_record_*`; đọc hồ sơ kiểm tra quyền theo khách hàng.

### POST `/documents/customs-entries`

URL: `http://127.0.0.1:8000/documents/customs-entries`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "lot_code": "LO-DEMO-001",
  "clearance_date": "2026-11-24",
  "exporter_id": 1,
  "importer_id": 2,
  "usd_to_vnd": "25000",
  "items": [
    {
      "name": "Áo thun",
      "name_en": "T-shirt",
      "hs_code": "61091000",
      "unit": "Cái",
      "quantity": 500,
      "unit_value_usd": "2.00",
      "import_duty_pct": "10",
      "vat_pct": "8"
    }
  ],
  "declaration_number": "TK-DEMO-001",
  "customer_id": 1,
  "freight_usd": "20",
  "insurance_usd": "0",
  "lcc_vnd": "10000"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/documents/customs-entries/{record_id}`

URL: `http://127.0.0.1:8000/documents/customs-entries/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### PUT `/documents/customs-entries/{record_id}`

URL: `http://127.0.0.1:8000/documents/customs-entries/{record_id}`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "lot_code": "LO-DEMO-001",
  "clearance_date": "2026-11-24",
  "exporter_id": 1,
  "importer_id": 2,
  "usd_to_vnd": "25000",
  "items": [
    {
      "name": "Áo thun",
      "name_en": "T-shirt",
      "hs_code": "61091000",
      "unit": "Cái",
      "quantity": 500,
      "unit_value_usd": "2.00",
      "import_duty_pct": "10",
      "vat_pct": "8"
    }
  ],
  "freight_usd": "20",
  "insurance_usd": "0",
  "lcc_vnd": "10000"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### GET `/documents/contracts`

URL: `http://127.0.0.1:8000/documents/contracts`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `status` (query, tùy chọn); `customer_id` (query, tùy chọn); `invoice_customer_id` (query, tùy chọn); `issued_from` (query, tùy chọn); `issued_to` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### GET `/documents/contracts/export`

URL: `http://127.0.0.1:8000/documents/contracts/export`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `status` (query, tùy chọn); `customer_id` (query, tùy chọn); `issued_from` (query, tùy chọn); `issued_to` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### POST `/documents/contracts`

URL: `http://127.0.0.1:8000/documents/contracts`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "title": "Hợp đồng dịch vụ mẫu",
  "issued_on": "2026-11-24",
  "terms": "Điều khoản dịch vụ mô phỏng",
  "issuer_name": "Công ty dịch vụ mẫu",
  "invoice_customer_id": 1
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/documents/contracts/{record_id}`

URL: `http://127.0.0.1:8000/documents/contracts/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### PUT `/documents/contracts/{record_id}`

URL: `http://127.0.0.1:8000/documents/contracts/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "title": "Hợp đồng dịch vụ mẫu",
  "issued_on": "2026-11-24",
  "terms": "Điều khoản dịch vụ mô phỏng",
  "issuer_name": "Công ty dịch vụ mẫu"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### PATCH `/documents/contracts/{record_id}/status`

URL: `http://127.0.0.1:8000/documents/contracts/{record_id}/status`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "status": "SIGNED",
  "note": "Ký hợp đồng"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### GET `/documents/contracts/{record_id}/print`

URL: `http://127.0.0.1:8000/documents/contracts/{record_id}/print`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### GET `/documents/invoices`

URL: `http://127.0.0.1:8000/documents/invoices`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `status` (query, tùy chọn); `customer_id` (query, tùy chọn); `contract_id` (query, tùy chọn); `issued_from` (query, tùy chọn); `issued_to` (query, tùy chọn); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### GET `/documents/invoices/export`

URL: `http://127.0.0.1:8000/documents/invoices/export`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `search` (query, tùy chọn); `status` (query, tùy chọn); `customer_id` (query, tùy chọn); `contract_id` (query, tùy chọn); `issued_from` (query, tùy chọn); `issued_to` (query, tùy chọn).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → xử lý tại route / service hồ sơ → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_list`.

### POST `/documents/invoices`

URL: `http://127.0.0.1:8000/documents/invoices`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Body JSON:

```json
{
  "items": [
    {
      "description": "Dịch vụ mua hộ và vận chuyển",
      "quantity": 1,
      "unit_price_vnd": "100000",
      "vat_pct": "0"
    }
  ],
  "contract_id": 1
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_insert`.

### GET `/documents/invoices/{record_id}`

URL: `http://127.0.0.1:8000/documents/invoices/{record_id}`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body: không cần.

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_customer`, `sp_record_get`.

### PUT `/documents/invoices/{record_id}`

URL: `http://127.0.0.1:8000/documents/invoices/{record_id}`

Quyền tại route: ADMIN, MANAGER. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "items": [
    {
      "description": "Dịch vụ mua hộ và vận chuyển",
      "quantity": 1,
      "unit_price_vnd": "100000",
      "vat_pct": "0"
    }
  ]
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_update`.

### PATCH `/documents/invoices/{record_id}/status`

URL: `http://127.0.0.1:8000/documents/invoices/{record_id}/status`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc).

Body JSON:

```json
{
  "status": "OFFICIAL",
  "official_number": "HD-DEMO-001",
  "issued_on": "2026-11-25"
}
```

Luồng file: [chung_tu.py](../BE/application/infrastructure/http/routes/documents/chung_tu.py) → [chung_tu.py](../BE/application/application/use_cases/documents/chung_tu.py) → DB adapter gọi stored procedure.

Model kiểm tra đầu vào: [chung_tu.py](../BE/application/domain/models/documents/chung_tu.py).

Thủ tục liên quan: `sp_business_write`, `sp_record_event`, `sp_record_get`, `sp_record_invoice_number`, `sp_record_update`.

### GET `/documents/partners/{record_id}/history`

URL: `http://127.0.0.1:8000/documents/partners/{record_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [duong_dan_ho_so.py](../BE/application/infrastructure/http/duong_dan_ho_so.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.

### GET `/documents/invoice-customers/{record_id}/history`

URL: `http://127.0.0.1:8000/documents/invoice-customers/{record_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [duong_dan_ho_so.py](../BE/application/infrastructure/http/duong_dan_ho_so.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.

### GET `/documents/contracts/{record_id}/history`

URL: `http://127.0.0.1:8000/documents/contracts/{record_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [duong_dan_ho_so.py](../BE/application/infrastructure/http/duong_dan_ho_so.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.

### GET `/documents/customs-entries/{record_id}/history`

URL: `http://127.0.0.1:8000/documents/customs-entries/{record_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [duong_dan_ho_so.py](../BE/application/infrastructure/http/duong_dan_ho_so.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.

### GET `/documents/invoices/{record_id}/history`

URL: `http://127.0.0.1:8000/documents/invoices/{record_id}/history`

Quyền tại route: ADMIN, MANAGER, SALE. Phạm vi khách và quyền theo thao tác được kiểm tra thêm trong use case.

Tham số: `record_id` (path, bắt buộc); `limit` (query, tùy chọn); `offset` (query, tùy chọn).

Body: không cần.

Luồng file: [duong_dan_ho_so.py](../BE/application/infrastructure/http/duong_dan_ho_so.py) → [ho_so.py](../BE/application/application/services/ho_so.py) → DB adapter gọi stored procedure.

Thủ tục liên quan: `sp_record_get`, `sp_record_history`.

## Mã lỗi thường gặp

- 401: thiếu token, token sai hoặc hết hạn. Login/refresh phải dùng đúng endpoint và body.
- 403: tài khoản không có quyền thực hiện thao tác.
- 404: không tồn tại hoặc nằm ngoài phạm vi khách SALE đang phụ trách.
- 409: trùng mã, sai bước trạng thái, thiếu tiền, vượt số lượng hay sai nội dung mã thu/hoàn đã dùng.
- 422: body hoặc dữ liệu liên kết không hợp lệ.

Luồng tiền được mô tả tại [THANH_TOAN_CONG_NO.md](THANH_TOAN_CONG_NO.md). Tên file được giữ để các liên kết cũ hoạt động; chức năng hiện tại chỉ là thu/hoàn và số còn thiếu.
