# Luồng hoạt động của repo

Repo dùng MySQL Docker tại cổng 3307, Backend tại 8001 và Gateway tại 8000.
Postman gọi Gateway bằng Bearer access token sau khi đăng nhập.

## Vai trò

| Vai trò | Quyền |
|---|---|
| ADMIN | Toàn bộ nghiệp vụ, tạo tài khoản và quản lý quyền |
| MANAGER — Quản lý | Cùng quyền ADMIN |
| SALE | Tự tạo khách, xử lý đơn mua và đơn vận chuyển cho khách được phân công, xem các hồ sơ liên quan |

Khách hàng chỉ có hồ sơ liên hệ trong `khach_hang`. Tạo khách không cần user_id.
Tài khoản nhân viên do ADMIN hoặc MANAGER tạo qua `POST /auth/register`.
Đăng ký cần Bearer token của quản lý. Body có `username`, `password`, `full_name`
và `role` thuộc ADMIN, MANAGER, SALE. Mặc định role là SALE.
SALE không tạo tài khoản và không tự đổi người phụ trách khách.

## Luồng demo

```mermaid
flowchart TD
    A["ADMIN hoặc Quản lý tạo tài khoản SALE"] --> B["SALE đăng nhập"]
    B --> C["SALE thêm hồ sơ khách"]
    C --> D["Chọn sản phẩm có SKU và mã HS"]
    D --> E["Lập báo giá"]
    E --> F["Xác nhận đặt mua"]
    F --> G["Ghi nhận đã mua"]
    G --> H["SALE xác nhận tạo đơn vận chuyển"]
    H --> I["Quản lý đóng kiện và nhập kho CN"]
    I --> J["Xuất kho, nhập kho VN và giao hàng"]
    J --> K["SALE hoàn tất đơn"]
    C --> L["Lập hợp đồng và hồ sơ chứng từ"]
    L --> M["Quản lý duyệt, ghi nhận bản ký"]
    M --> N["Nhân viên ghi nhận bản ký khách gửi lại"]
    N --> O["Quản lý lưu trữ và xử lý hóa đơn"]
```

## Tạo đơn theo thứ tự

1. SALE đăng nhập bằng `POST /auth/login`.
2. Gửi `POST /customers` với
   `{"name":"Khách Demo","phone":"0901234567","address":"Hà Nội"}`.
   Server tự gán SALE hiện tại. Lưu id trả về làm customer_id.
3. Tạo SKU qua `POST /catalog/products`. SKU đủ dữ liệu khai báo cần mã HS,
   tên tiếng Anh và giá khai USD. Chọn id sản phẩm khi tạo báo giá.
4. `POST /purchasing/orders` với customer_id, kind=QUOTE và danh sách items.
5. `PUT /purchasing/orders/{id}/quote` với tỷ giá và phí để chốt báo giá.
6. `PATCH /purchasing/orders/{id}/status` lần lượt SUBMITTED và PURCHASED.
7. `POST /purchasing/orders/{id}/tracking` ghi mã vận đơn shop.
8. `POST /purchasing/orders/{id}/shipment` với
   `{"recipient_name":"An","recipient_phone":"0901234567","recipient_address":"Hà Nội"}`.
   Server lấy khách, dòng hàng và phí từ báo giá để tạo đơn vận chuyển.
   Cùng một đơn mua gửi lại sẽ trả đơn vận chuyển đã có.
9. Quản lý xác nhận đơn vận chuyển bằng `PATCH /orders/{id}/status` với CONFIRMED.
   Đóng kiện qua `POST /packages`, nhập và xuất hai kho rồi DELIVERED.
10. SALE gửi COMPLETED trên đơn mua. Server kiểm tra vận đơn shop, hai mốc kho
    và đơn vận chuyển đã DELIVERED.

Đơn mua nằm trong `ho_so`, đơn vận chuyển nằm trong `don_hang`.
Mã liên kết shipment_id trên đơn mua nối hai hồ sơ.
SALE khác không được đọc hoặc tạo vận chuyển cho đơn của khách ngoài phạm vi.

## Chứng từ

SALE lập hồ sơ và tải file khách gửi vào API attachments.
Quản lý duyệt và thực hiện bước tài chính.
Tờ khai lưu mã HS theo từng dòng. Hợp đồng và hóa đơn lưu trạng thái, số và file mẫu.
Nhân viên tải tài liệu từ API attachments để gửi khách bên ngoài hệ thống.
Hóa đơn hiện tham chiếu hợp đồng của khách.

## Cập nhật database cũ

Sao lưu database trước khi chạy `sql/cms_logistics_staff_roles.sql`, rồi nạp lại
các file procedure theo thứ tự trong README. Script bỏ cột tài khoản khách.
Tài khoản có role CUSTOMER, ACCOUNTANT, WAREHOUSE được chuyển sang SALE khóa.
ADMIN hoặc Quản lý xét lại và mở bằng `PATCH /users/{id}/access`.
Database đầy đủ có 23 bảng, gồm các bảng nghiệp vụ và 8 bảng tài chính mới.
Xem [thanh toán và công nợ](THANH_TOAN_CONG_NO.md).

## Thanh toán và công nợ

Sau khi xác nhận đặt mua, các khoản tiền hàng, phí mua hộ và cước được chốt vào sổ.
Quản lý tạo phiếu thu, xác nhận và phân bổ vào một hoặc nhiều đơn cùng khách.
Khoản thu cước cũ được kế thừa bằng ID nguồn duy nhất.
Trước khi hoàn tất, Backend kiểm tra số còn thiếu hoặc công nợ trả sau được duyệt.
Tạo hóa đơn và thu tiền là hai thao tác độc lập, có thể đối chiếu qua liên kết đơn.

## Tất cả API hiện có

Method và đường dẫn dưới đây được lấy từ OpenAPI của Backend hiện tại.
GET chọn Body none. Request ghi dữ liệu chọn Body raw JSON.
Body mẫu cho ba phân hệ nằm ở [hướng dẫn CMS](CMS_ERP_API.md).

| Method | URL |
|---|---|
| GET | `http://127.0.0.1:8000/gateway/health` |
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
| POST | `http://127.0.0.1:8000/customers` |
| GET | `http://127.0.0.1:8000/customers/{customer_id}` |
| PATCH | `http://127.0.0.1:8000/customers/{customer_id}` |
| DELETE | `http://127.0.0.1:8000/customers/{customer_id}` |
| POST | `http://127.0.0.1:8000/orders` |
| GET | `http://127.0.0.1:8000/orders` |
| GET | `http://127.0.0.1:8000/orders/{order_id}` |
| PATCH | `http://127.0.0.1:8000/orders/{order_id}` |
| PATCH | `http://127.0.0.1:8000/orders/{order_id}/status` |
| POST | `http://127.0.0.1:8000/warehouses` |
| GET | `http://127.0.0.1:8000/warehouses` |
| GET | `http://127.0.0.1:8000/warehouses/{warehouse_id}` |
| PATCH | `http://127.0.0.1:8000/warehouses/{warehouse_id}` |
| DELETE | `http://127.0.0.1:8000/warehouses/{warehouse_id}` |
| POST | `http://127.0.0.1:8000/packages` |
| GET | `http://127.0.0.1:8000/packages` |
| GET | `http://127.0.0.1:8000/packages/{package_id}` |
| PATCH | `http://127.0.0.1:8000/packages/{package_id}` |
| PATCH | `http://127.0.0.1:8000/packages/{package_id}/status` |
| GET | `http://127.0.0.1:8000/packages/{package_id}/history` |
| POST | `http://127.0.0.1:8000/payments` |
| GET | `http://127.0.0.1:8000/payments` |
| POST | `http://127.0.0.1:8000/payments/refunds` |
| GET | `http://127.0.0.1:8000/payments/{payment_id}` |
| GET | `http://127.0.0.1:8000/orders/{order_id}/payment-summary` |
| GET | `http://127.0.0.1:8000/reports/orders` |
| GET | `http://127.0.0.1:8000/reports/warehouses` |
| GET | `http://127.0.0.1:8000/reports/payments` |
| GET | `http://127.0.0.1:8000/catalog/entries/{kind}` |
| PUT | `http://127.0.0.1:8000/catalog/entries/{kind}/{code}` |
| GET | `http://127.0.0.1:8000/catalog/brand-rights` |
| POST | `http://127.0.0.1:8000/catalog/brand-rights` |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}` |
| PUT | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}` |
| GET | `http://127.0.0.1:8000/catalog/products` |
| POST | `http://127.0.0.1:8000/catalog/products` |
| GET | `http://127.0.0.1:8000/catalog/products/export` |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}` |
| PUT | `http://127.0.0.1:8000/catalog/products/{record_id}` |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/history` |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/attachments` |
| POST | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/attachments` |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/attachments/{file_id}` |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/history` |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/attachments` |
| POST | `http://127.0.0.1:8000/catalog/products/{record_id}/attachments` |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/attachments/{file_id}` |
| POST | `http://127.0.0.1:8000/purchasing/orders` |
| GET | `http://127.0.0.1:8000/purchasing/orders` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}` |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}` |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}/quote` |
| PATCH | `http://127.0.0.1:8000/purchasing/orders/{order_id}/status` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/history` |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking` |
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
| GET | `http://127.0.0.1:8000/documents/lcc-rates` |
| PUT | `http://127.0.0.1:8000/documents/lcc-rates/{vehicle}` |
| POST | `http://127.0.0.1:8000/documents/declaration-estimates` |
| GET | `http://127.0.0.1:8000/documents/customs-entries` |
| POST | `http://127.0.0.1:8000/documents/customs-entries` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/export` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/customs-entries/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/approvers` |
| GET | `http://127.0.0.1:8000/documents/contracts` |
| POST | `http://127.0.0.1:8000/documents/contracts` |
| GET | `http://127.0.0.1:8000/documents/contracts/export` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/contracts/{record_id}` |
| PATCH | `http://127.0.0.1:8000/documents/contracts/{record_id}/status` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/print` |
| GET | `http://127.0.0.1:8000/documents/invoices` |
| POST | `http://127.0.0.1:8000/documents/invoices` |
| GET | `http://127.0.0.1:8000/documents/invoices/export` |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}` |
| PUT | `http://127.0.0.1:8000/documents/invoices/{record_id}` |
| PATCH | `http://127.0.0.1:8000/documents/invoices/{record_id}/status` |
| GET | `http://127.0.0.1:8000/documents/partners/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/attachments` |
| POST | `http://127.0.0.1:8000/documents/contracts/{record_id}/attachments` |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/attachments/{file_id}` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/attachments` |
| POST | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/attachments` |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/attachments/{file_id}` |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/history` |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/attachments` |
| POST | `http://127.0.0.1:8000/documents/invoices/{record_id}/attachments` |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/attachments/{file_id}` |
| GET | `http://127.0.0.1:8000/finance/ui` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/financial-summary` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/charges` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/charges/adjustments` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/charges/{charge_id}/approve` |
| GET | `http://127.0.0.1:8000/customers/{customer_id}/financial-policy` |
| PUT | `http://127.0.0.1:8000/customers/{customer_id}/financial-policy` |
| POST | `http://127.0.0.1:8000/finance/transactions` |
| GET | `http://127.0.0.1:8000/finance/transactions` |
| GET | `http://127.0.0.1:8000/finance/transactions/{payment_id}` |
| POST | `http://127.0.0.1:8000/finance/transactions/{payment_id}/confirm` |
| POST | `http://127.0.0.1:8000/finance/transactions/{payment_id}/allocations` |
| POST | `http://127.0.0.1:8000/finance/transactions/{payment_id}/{action}` |
| GET | `http://127.0.0.1:8000/customers/{customer_id}/receivables` |
| POST | `http://127.0.0.1:8000/finance/credit-approvals` |
| POST | `http://127.0.0.1:8000/finance/credit-approvals/{approval_id}/{action}` |
| GET | `http://127.0.0.1:8000/documents/invoices/{invoice_id}/order-allocations` |
| POST | `http://127.0.0.1:8000/documents/invoices/{invoice_id}/order-allocations` |
| POST | `http://127.0.0.1:8000/documents/invoices/{invoice_id}/order-allocations/{allocation_id}/void` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/complete` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipments` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipments` |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/freight-finalizations` |
| POST | `http://127.0.0.1:8000/finance/reconciliation` |
| GET | `http://127.0.0.1:8000/finance/reconciliation/exceptions` |
| PATCH | `http://127.0.0.1:8000/finance/reconciliation/exceptions/{source_key}/owner` |
| GET | `http://127.0.0.1:8000/finance/receivables` |
| GET | `http://127.0.0.1:8000/finance/transactions/{payment_id}/history` |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/financial-history` |
