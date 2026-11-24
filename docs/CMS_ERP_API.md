# Sản phẩm, Đặt hàng và Chứng từ

Ba phân hệ mới dùng Gateway tại `http://127.0.0.1:8000`, xác thực bằng
`Authorization: Bearer <access_token>`. Dữ liệu vận chuyển cũ gồm 10 bảng.
Database cài đầy đủ có 23 bảng sau khi nạp thêm sql/cms_logistics_receivables.sql.
Năm bảng hồ sơ gồm `ho_so` cho các loại hồ sơ,
`lich_su_ho_so` cho lịch sử, `tep_dinh_kem` cho file đính kèm,
`bo_dem_chung_tu` cho số chứng từ và `quyen_duyet_chung_tu` cho quyền duyệt.
Thông tin liên kết vận chuyển và số hóa đơn chính thức được lưu trực tiếp trên hồ sơ.

## Cài đặt

Database đã có vai trò cũ cần chạy [migration vai trò](../sql/cms_logistics_staff_roles.sql)
trước khi cài lại các stored procedure. Migration bỏ liên kết tài khoản khách.
Tài khoản CUSTOMER, ACCOUNTANT và WAREHOUSE cũ được chuyển thành SALE khóa,
quản lý có thể xét lại vai trò và mở khóa bằng API tài khoản.


- Với database đã có các bảng CMS tên tiếng Anh, dừng Backend và chạy
  [script đổi tên bảng](../sql/cms_logistics_erp_rename.sql) **trước khi** nạp schema mới.
  Script đổi tên trực tiếp để giữ dữ liệu và khóa ngoại.
- Nạp [cms_logistics_erp.sql](../sql/cms_logistics_erp.sql) vào database
  `cms_logistics` để tạo các bảng cần thiết. Có thể chạy lại.
- Nếu đã dùng schema 18 bảng CMS trước đây, dừng Backend và chạy thêm
  [script chuyển dữ liệu](../sql/cms_logistics_erp_upgrade.sql) trước khi khởi động lại.
  Script giữ ID và liên kết hồ sơ, có thể chạy lại và giữ các bảng nguồn để đối chiếu.
  Dữ liệu lịch sử, file đính kèm, số chứng từ và quyền duyệt tiếp tục dùng các bảng hiện có.
- Để bỏ các trường cũ khỏi dữ liệu chính trên database hiện có, dừng Backend, chạy lại
  [thủ tục đăng nhập](../sql/cms_logistics_procedures.sql), rồi chạy
  [script dọn dữ liệu](../sql/cms_logistics_cleanup.sql) sau khi đã cập nhật schema CMS.
  Script xóa các trường đã bỏ khỏi hồ sơ hiện tại và tài khoản. Lịch sử thao tác được giữ lại.
- Nếu tạo database Docker mới, Compose tự nạp migration. Với volume có sẵn,
  chạy SQL thủ công. Sau đó khởi động hoặc reload Backend.
- Tài khoản đăng nhập bằng `POST http://127.0.0.1:8000/auth/login`. Trừ endpoint đăng nhập,
  mọi ví dụ bên dưới đều dùng Bearer token. ID phải thay bằng giá trị từ response.
- Các thao tác `PUT` trên hồ sơ là cập nhật toàn bộ các trường có thể sửa.
  Kết quả hồ sơ có `id`, `code`, `status` và `data`.
  Lịch sử và file đính kèm được gắn với hồ sơ. File gửi qua JSON Base64, tối đa 512 KiB/file.

## Thanh toán toàn đơn

Xem [hướng dẫn công nợ](THANH_TOAN_CONG_NO.md) để thu tiền hàng, phí mua hộ và vận chuyển
trong cùng sổ, phân bổ tiền, duyệt trả sau và gắn hóa đơn.
Đơn còn nợ bị chặn hoàn tất theo chính sách mặc định.

## Tài khoản và phân quyền

Có ba vai trò `ADMIN`, `MANAGER` (Quản lý) và `SALE`.
ADMIN và MANAGER có cùng quyền. SALE chỉ xử lý khách được phân công, đơn mua,
đơn vận chuyển, thanh toán và chứng từ liên quan. Danh mục dùng chung để tra cứu sản phẩm.
Khách hàng là hồ sơ liên hệ, không có tài khoản đăng nhập.

ADMIN hoặc MANAGER dùng Bearer token để gọi `POST /auth/register` với
`{"username":"sale_demo","password":"DemoPass@123","full_name":"Nhân viên demo","role":"SALE"}`.
Nhân viên đăng nhập qua `POST /auth/login`.
SALE gọi `POST /customers` với
`{"name":"Khách demo","phone":"0901234567","address":"Hà Nội"}`.
Hệ thống tự gán SALE đang đăng nhập làm người phụ trách.

## Demo từ đầu

1. ADMIN hoặc Quản lý đăng nhập và tạo tài khoản SALE.
2. SALE đăng nhập, tự thêm khách, chọn sản phẩm và tạo báo giá.
3. SALE xác nhận đặt mua và ghi nhận đã mua.
4. SALE xác nhận tạo đơn vận chuyển từ đơn mua, nhập người nhận.
5. ADMIN hoặc Quản lý quản lý kho, đóng kiện và ghi các mốc giao hàng.
6. SALE hoàn tất đơn của khách mình. Chứng từ được nhân viên nhập, quản lý duyệt và lưu.

## Sản phẩm

1. **ADMIN khai báo danh mục**. Gửi `PUT http://127.0.0.1:8000/catalog/entries/UNIT/PCS`:

   ```json
   {"name":"Cái"}
   ```

   Tạo tương tự `COUNTRY/CN`, `CATEGORY/GEAR` và `PACKAGE_TYPE/BOX`.
   `active: false` ngừng dùng một mã cho SKU mới.

2. **Tạo quyền thương hiệu** bằng `POST http://127.0.0.1:8000/catalog/brand-rights`:

   ```json
   {
     "code":"BR-01","customer_id":1,"brand":"Demo Brand","grantor":"Nhà sản xuất",
     "grantee":"Nhà phân phối","authorization_number":"AUTH-01",
     "valid_from":"2026-01-01","valid_to":"2027-12-31"
   }
   ```

   Lưu ID để gắn SKU. API hỗ trợ bộ lọc khách, từ khóa, ngày hiệu lực/ngày hết hạn,
   trả trạng thái hiệu lực, lưu lịch sử và nhận file ủy quyền.

3. **Khai SKU** bằng `POST http://127.0.0.1:8000/catalog/products`:

   ```json
   {
     "sku":"SKU-001","customer_id":1,"name_vi":"Phụ kiện","name_en":"Accessory",
     "hs_code":"123456","model":"M01","brand":"Demo Brand","brand_right_id":1,
     "declared_price_usd":"10.50","unit_code":"PCS","country_code":"CN",
     "category_code":"GEAR","package_type_code":"BOX","lot_code":"LOT-001",
     "label":"Made in China","declaration_status":"DECLARED"
   }
   ```

4. Gọi `GET http://127.0.0.1:8000/catalog/products?status=DECLARED&lot_code=LOT-001`.
   Tải Excel bằng `GET /catalog/products/export`.

## Đặt hàng

1. **SALE phụ trách khách hoặc ADMIN tạo báo giá** bằng `POST http://127.0.0.1:8000/purchasing/orders`:

   ```json
   {
     "customer_id":1,"kind":"QUOTE",
     "items":[{"product_id":1,"name":"Phụ kiện","quantity":2,"unit_price_cny":"10.00"}]
   }
   ```

   Có thể tạo hồ sơ loại `ORDER` trực tiếp. Nếu đã có báo giá, tiếp tục xử lý bằng ID
   báo giá hiện có. API từ chối tạo trùng khi gửi `source_quote_id`.

2. Ghi tỷ giá, cước và báo giá bằng `PUT /purchasing/orders/{id}/quote`. Đơn chuyển sang `QUOTED`:

   ```json
   {"cny_to_vnd":"3500","purchasing_fee_vnd":"100","shipping_fee_vnd":"200"}
   ```

   Tổng báo giá lấy tiền hàng CNY quy đổi theo tỷ giá gửi vào, cộng phí mua và phí vận chuyển.
   SALE gửi `PATCH /purchasing/orders/{id}/status` với `{"status":"SUBMITTED"}`.
   Hệ thống đổi báo giá thành đơn và giữ nguyên mã, ID. Sau khi mua, ADMIN hoặc MANAGER
   ghi nhận bằng `{"status":"PURCHASED"}` qua cùng API.

3. Ghi vận đơn shop bằng `POST /purchasing/orders/{id}/tracking`:

   ```json
   {
     "tracking_code":"CNSHOP-001","carrier":"Shop demo","status":"DISPATCHED",
     "occurred_at":"2026-11-01T09:00:00+07:00","location":"Trung Quốc"
   }
   ```

   SALE xác nhận tạo vận chuyển bằng `POST /purchasing/orders/{id}/shipment` với:

   ```json
   {"recipient_name":"An","recipient_phone":"0901234567","recipient_address":"Hà Nội"}
   ```

   Backend tự lấy khách, dòng hàng và phí vận chuyển của báo giá, tạo đơn vận chuyển và
   liên kết trong cùng giao dịch. Gửi lại trả đơn đã có để tránh tạo trùng.
   Có thể dùng `PUT /purchasing/orders/{id}/shipment` để liên kết đơn vận chuyển cùng khách
   đã tạo trước bằng `POST /orders`.
   ADMIN hoặc Quản lý đóng kiện, nhập/xuất kho và giao hàng.

4. SALE hoặc ADMIN gửi `PATCH /purchasing/orders/{id}/status` với
   `{"status":"COMPLETED"}`. Backend kiểm tra mã vận đơn shop, mốc nhập kho CN/VN
   và trạng thái giao đủ hàng trên đơn vận chuyển. Các mốc chi tiết vẫn có thể ghi riêng
   khi vận hành cần chúng. Khi tạm dừng hoặc hủy, gửi kèm `note` ghi lý do.

## Chứng từ

1. **Khai báo đối tác và khách hàng hóa đơn.** Tạo đối tác bằng `POST /documents/partners`
   với `{"code":"EXPORT-01","name":"Đơn vị xuất khẩu","partner_type":"EXPORTER"}`.
   Tạo thêm đối tác `IMPORTER` và hồ sơ khách qua `POST /documents/invoice-customers`:

   ```json
   {
     "code":"INV-CUSTOMER","customer_id":1,"name":"Công ty Demo","party_type":"COMPANY",
     "tax_code":"0123456789","address":"Hà Nội"
   }
   ```

   Hồ sơ hỗ trợ thông tin đại diện, mã định danh, quận/huyện và lịch sử.

2. **Ước tính trị giá, thuế và LCC.** Kế toán cấu hình LCC có ngày hiệu lực tại
   `PUT /documents/lcc-rates/TRUCK_13M`, body `{"amount_vnd":"100000","effective_date":"2026-01-01"}`.
   Gửi `POST /documents/declaration-estimates` với ví dụ:

   ```json
   {
     "usd_to_vnd":"25000","freight_usd":"2","vehicle":"TRUCK_13M",
     "items":[{"name":"Phụ kiện","quantity":2,"unit_value_usd":"10.50","import_duty_pct":"5","vat_pct":"10"}]
   }
   ```

   Phí vận chuyển/bảo hiểm USD được phân bổ vào từng dòng. Tỷ giá, thuế suất và VAT dùng
   đúng số người dùng nhập. Đây là phép tính ước tính nội bộ. API không tự tra thuế suất
   theo mã HS hoặc gửi dữ liệu tới hệ thống hải quan.

3. **Lưu lịch sử khai hàng.** Gửi `POST /documents/customs-entries`:

   ```json
   {
     "declaration_number":"HQ-001","customer_id":1,"lot_code":"LOT-001",
     "clearance_date":"2026-11-01","exporter_id":1,"importer_id":2,"usd_to_vnd":"25000",
     "items":[{
       "product_id":1,"name":"Phụ kiện","name_en":"Accessory","hs_code":"123456","quantity":2,
       "unit_code":"PCS","unit_value_usd":"10.50","import_duty_pct":"5","vat_pct":"10"
     }]
   }
   ```

   Có thể lọc mã HS, ngày thông quan, khách, số tờ khai, lô hàng, đơn vị xuất và nhập.
   Lịch sử sửa luôn giữ dấu vết. Xuất Excel bằng `GET /documents/customs-entries/export`.

4. **Lập hợp đồng.** Gửi `POST /documents/contracts` với body:

   ```json
   {
     "invoice_customer_id":1,"title":"Hợp đồng dịch vụ vận chuyển","issued_on":"2026-11-01",
     "valid_until":"2027-11-01","terms":"Nội dung thỏa thuận","issuer_name":"Đơn vị Logistics"
   }
   ```

   Số cấp theo năm, mặc định `HD-YYYY-NNNNNN`. Tải bản HTML để in bằng
   `GET /documents/contracts/{id}/print`. Dùng `PATCH /documents/contracts/{id}/status`
   để đi theo luồng:

   `DRAFT → SALES_APPROVED → DIRECTOR_SIGNED → SENT_TO_CUSTOMER → CUSTOMER_RETURNED → ARCHIVED`.
   Bước `PENDING_SALES_APPROVAL` và `ACCOUNTING_RECEIVED` có thể dùng khi cần theo dõi riêng.

   Trước `DIRECTOR_SIGNED`, upload file đã ký vào `/documents/contracts/{id}/attachments`
   và truyền ID của file bằng `{"status":"DIRECTOR_SIGNED","attachment_id":3}`.
   `SENT_TO_CUSTOMER` công bố file cho tài khoản CUSTOMER liên kết. Nhân viên tải file qua API attachments của hợp đồng.
   Khi nhận bản ký từ khách bên ngoài hệ thống, nhân viên tải file lên attachments và chuyển
   `CUSTOMER_RETURNED` kèm `attachment_id`. Quản lý lưu trữ bằng `ARCHIVED`.

5. **Yêu cầu xuất và ghi nhận hóa đơn.** Gửi `POST /documents/invoices` sau khi hợp đồng đã
   được kế toán tiếp nhận hoặc lưu trữ:

   ```json
   {
     "contract_id":1,"customs_entry_ids":[1],
     "items":[{"description":"Phí dịch vụ","quantity":1,"unit_price_vnd":"1000000","vat_pct":"10"}]
   }
   ```

   Luồng demo gồm `WAITING → SALES_REVIEW → SALES_APPROVED → DIRECTOR_APPROVED → OFFICIAL → SENT_TO_CUSTOMER → COMPLETED`.
   Có thể dùng thêm `DRAFT` và `RETURNED_TO_ACCOUNTING` khi cần theo dõi riêng.
   Bước `OFFICIAL` cần số và ngày phát hành thực tế cùng ID file hóa đơn:

   ```json
   {"status":"OFFICIAL","official_number":"INV-2026-0001","issued_on":"2026-11-01","attachment_id":4}
   ```

   API lưu và theo dõi bản hóa đơn được cung cấp. Duyệt/ký và phát hành pháp lý
   được thực hiện bên ngoài hệ thống trước khi ghi nhận. Nhân viên tải file qua API attachments của hóa đơn để gửi cho khách bên ngoài hệ thống.

6. **Duyệt chứng từ.** ADMIN và MANAGER có quyền duyệt và thực hiện các bước tài chính.
   SALE chỉ lập và theo dõi hồ sơ của khách phụ trách. Quyền bổ sung của nhân viên
   không cấp quyền quản lý. Các lần đổi trạng thái đều có lịch sử.

Mẫu body file đính kèm và file khách trả lại:

```json
{"file_name":"tai-lieu.pdf","media_type":"application/pdf","content_base64":"BASE64_CUA_FILE"}
```

## Kiểm thử

```bash
BE/.venv/bin/python BE/tests/check_cms.py
```

Script dùng kết nối trong `BE/.env` hoặc biến `CMS_TEST_DATABASE_URL` được cấp riêng.
Nó tạo database tạm, đi qua Gateway và dọn database sau khi kết thúc.

## Danh sách endpoint mới


### /catalog

| Method | URL | HTTP thành công |
|---|---|---|
| GET | `http://127.0.0.1:8000/catalog/entries/{kind}` | 200 |
| PUT | `http://127.0.0.1:8000/catalog/entries/{kind}/{code}` | 200 |
| GET | `http://127.0.0.1:8000/catalog/brand-rights` | 200 |
| POST | `http://127.0.0.1:8000/catalog/brand-rights` | 201 |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}` | 200 |
| GET | `http://127.0.0.1:8000/catalog/products` | 200 |
| POST | `http://127.0.0.1:8000/catalog/products` | 201 |
| GET | `http://127.0.0.1:8000/catalog/products/export` | 200 |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/catalog/products/{record_id}` | 200 |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/attachments` | 200 |
| POST | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/attachments` | 201 |
| GET | `http://127.0.0.1:8000/catalog/brand-rights/{record_id}/attachments/{file_id}` | 200 |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/attachments` | 200 |
| POST | `http://127.0.0.1:8000/catalog/products/{record_id}/attachments` | 201 |
| GET | `http://127.0.0.1:8000/catalog/products/{record_id}/attachments/{file_id}` | 200 |


### /purchasing

| Method | URL | HTTP thành công |
|---|---|---|
| POST | `http://127.0.0.1:8000/purchasing/orders` | 201 |
| GET | `http://127.0.0.1:8000/purchasing/orders` | 200 |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}` | 200 |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}` | 200 |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}/quote` | 200 |
| PATCH | `http://127.0.0.1:8000/purchasing/orders/{order_id}/status` | 200 |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/history` | 200 |
| PUT | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment` | 200 |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/shipment` | 201 |
| POST | `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking` | 201 |
| GET | `http://127.0.0.1:8000/purchasing/orders/{order_id}/tracking` | 200 |


### /documents

| Method | URL | HTTP thành công |
|---|---|---|
| GET | `http://127.0.0.1:8000/documents/partners` | 200 |
| POST | `http://127.0.0.1:8000/documents/partners` | 201 |
| GET | `http://127.0.0.1:8000/documents/partners/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/documents/partners/{record_id}` | 200 |
| DELETE | `http://127.0.0.1:8000/documents/partners/{record_id}` | 200 |
| GET | `http://127.0.0.1:8000/documents/invoice-customers` | 200 |
| POST | `http://127.0.0.1:8000/documents/invoice-customers` | 201 |
| GET | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}` | 200 |
| DELETE | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}` | 200 |
| GET | `http://127.0.0.1:8000/documents/lcc-rates` | 200 |
| PUT | `http://127.0.0.1:8000/documents/lcc-rates/{vehicle}` | 200 |
| POST | `http://127.0.0.1:8000/documents/declaration-estimates` | 200 |
| GET | `http://127.0.0.1:8000/documents/customs-entries` | 200 |
| POST | `http://127.0.0.1:8000/documents/customs-entries` | 201 |
| GET | `http://127.0.0.1:8000/documents/customs-entries/export` | 200 |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/documents/customs-entries/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/documents/approvers` | 200 |
| GET | `http://127.0.0.1:8000/documents/contracts` | 200 |
| POST | `http://127.0.0.1:8000/documents/contracts` | 201 |
| GET | `http://127.0.0.1:8000/documents/contracts/export` | 200 |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/documents/contracts/{record_id}` | 200 |
| PATCH | `http://127.0.0.1:8000/documents/contracts/{record_id}/status` | 200 |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/print` | 200 |
| GET | `http://127.0.0.1:8000/documents/invoices` | 200 |
| POST | `http://127.0.0.1:8000/documents/invoices` | 201 |
| GET | `http://127.0.0.1:8000/documents/invoices/export` | 200 |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}` | 200 |
| PUT | `http://127.0.0.1:8000/documents/invoices/{record_id}` | 200 |
| PATCH | `http://127.0.0.1:8000/documents/invoices/{record_id}/status` | 200 |
| GET | `http://127.0.0.1:8000/documents/partners/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/documents/invoice-customers/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/attachments` | 200 |
| POST | `http://127.0.0.1:8000/documents/contracts/{record_id}/attachments` | 201 |
| GET | `http://127.0.0.1:8000/documents/contracts/{record_id}/attachments/{file_id}` | 200 |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/attachments` | 200 |
| POST | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/attachments` | 201 |
| GET | `http://127.0.0.1:8000/documents/customs-entries/{record_id}/attachments/{file_id}` | 200 |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/history` | 200 |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/attachments` | 200 |
| POST | `http://127.0.0.1:8000/documents/invoices/{record_id}/attachments` | 201 |
| GET | `http://127.0.0.1:8000/documents/invoices/{record_id}/attachments/{file_id}` | 200 |
