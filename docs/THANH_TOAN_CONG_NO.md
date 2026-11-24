# Thanh toán toàn đơn và công nợ

Bản mô phỏng dùng VND và ba vai trò đã có. SALE xem công nợ của khách phụ trách,
xin trả sau và hoàn tất đơn. ADMIN và Quản lý ghi thu/hoàn, xác nhận, phân bổ,
điều chỉnh và duyệt công nợ. Giao dịch không thực hiện chuyển tiền ngân hàng.

Database cài đầy đủ có 23 bảng: 15 bảng hiện có và 8 bảng tài chính mới.
Các bảng mới là khoan_phai_thu, giao_dich_tien, phan_bo_thanh_toan,
duyet_cong_no, phan_bo_hoa_don, lien_ket_van_chuyen, chinh_sach_cong_no,
ngoai_le_doi_soat. Lịch sử dùng lich_su_ho_so.

## Chạy với Docker

Database Docker mới tự nạp sql/cms_logistics_receivables.sql.
Volume cũ cần nạp file này một lần sau schema hồ sơ. Chạy lại an toàn.
Khởi động lại Backend và Gateway sau khi cập nhật code.

Từ BE, backfill và đối soát:

```bash
.venv/bin/python -m application.doi_soat_cong_no --actor-id 1 --dry-run
.venv/bin/python -m application.doi_soat_cong_no --actor-id 1
```

Thay 1 bằng ID ADMIN hoặc MANAGER hoạt động. Có thể giới hạn --customer-id.
Dry-run rollback thay đổi sổ. Chạy thật lặp lại không nhân đôi giao dịch và khoản phải thu.

## Test đơn đang dùng

Vào http://127.0.0.1:8000/finance/ui để dùng giao diện công nợ.
Đăng nhập bằng tài khoản nhân viên. Token giữ trong bộ nhớ của trang.
Nhập ID đơn mua để xem tổng, đã thu, đã hoàn, còn thiếu và các hóa đơn liên quan.
Nhập ID khách để xem tiền chưa phân bổ, nợ hiện tại, hạn trả và quá hạn.
Quản lý tạo phiếu chờ, kiểm tra tiền thực nhận, xác nhận và phân bổ.
Bấm hoàn tất sẽ kiểm tra vận hành và công nợ ở Backend.

Trong Postman, dùng Bearer token và Body raw JSON cho các lệnh ghi.
Các giá trị tiền là chuỗi. Dùng ID đơn mua trong /purchasing/orders,
không lấy ID vận chuyển trong /orders thay cho ID đơn mua.

1. GET http://127.0.0.1:8000/purchasing/orders/1/financial-summary.
   Tổng gồm tiền hàng quy đổi, phí mua hộ và cước. Khoản 80.000 đã thu qua vận chuyển
   được kế thừa vào đã thu đúng một lần. Đọc amount_outstanding để biết cần thu thêm.

2. POST http://127.0.0.1:8000/finance/transactions:

```json
{
  "customer_id": 5,
  "transaction_type": "RECEIPT",
  "amount": "87520000",
  "method": "BANK_TRANSFER",
  "reference_code": "THU-PO-1-001",
  "idempotency_key": "THU-PO-1-001",
  "occurred_at": "2026-11-24T10:00:00+07:00",
  "reason": "Khách thanh toán tiền hàng và phí còn lại"
}
```

Số tiền trên là ví dụ theo đơn 500 áo đã demo. Luôn dùng số còn thiếu thực tế.
Response PENDING chưa cộng vào đã thu. Lưu ID giao dịch, ví dụ 2.

3. POST http://127.0.0.1:8000/finance/transactions/2/confirm:

```json
{
  "idempotency_key": "PB-THU-PO-1-001",
  "allocations": [{"order_id": 1, "amount": "87520000"}]
}
```

Confirm và phân bổ cùng giao dịch DB. Nếu phân bổ sai, toàn bộ request rollback.
Có thể confirm không Body để giữ tiền chưa phân bổ, rồi POST /allocations sau.
Một phiếu thu phân bổ được nhiều đơn cùng khách. Gửi lại cùng key và nội dung
không tạo thu lần hai. Key cũ với nội dung khác trả 409.
Chỉ giao dịch CONFIRMED có hiệu lực. Tổng phân bổ bị giới hạn bởi số tiền phiếu.

4. Đọc lại financial-summary. Khi balance_due bằng 0 và không có hoàn/điều chỉnh
đang chờ thì financially_settled là true. Thu thừa có credit_balance và OVERPAID,
không được coi là tất toán. Hoàn đã xác nhận làm giảm net_collected.

5. POST http://127.0.0.1:8000/purchasing/orders/1/complete.
PATCH trạng thái COMPLETED cũ cũng chạy cùng guard.
Mặc định thiếu tiền phải thu thêm hoặc có trả sau được duyệt.
Đơn đã hoàn tất trước nâng cấp vẫn giữ trạng thái vận hành, công nợ xuất hiện
trong báo cáo ngoại lệ để quản lý xử lý.

## Trả sau và chính sách

POST /finance/credit-approvals, SALE được gửi:

```json
{
  "customer_id": 5,
  "order_id": 1,
  "approved_limit": "1000000",
  "due_at": "2026-12-24T17:00:00+07:00",
  "reason": "Khách xin trả trong tháng",
  "idempotency_key": "CN-PO-1-001"
}
```

Quản lý POST /finance/credit-approvals/{id}/approve với
{"reason":"Đã kiểm tra và đồng ý"}. Hạn mức đơn phải bao phủ dư nợ.
Bỏ order_id để duyệt hạn mức khách; tổng nợ của khách phải nằm trong hạn mức.
Approval hết hạn hoặc vượt hạn mức không bỏ qua guard.
Đóng vận hành bằng công nợ vẫn giữ số còn thiếu trong summary và báo cáo.
POST /revoke với reason để thu hồi approval.

PUT /customers/5/financial-policy:

```json
{
  "require_settlement_on_completion": true,
  "require_payment_before_delivery": false,
  "purchase_payment_pct": "0",
  "maker_checker_threshold": "100000000"
}
```

Ba chính sách mua, giao, hoàn tất độc lập. Mặc định chỉ chặn hoàn tất.
Ngưỡng maker-checker áp dụng khoản hoàn và giảm trừ: người duyệt phải khác người tạo.

## Hoàn, đảo, điều chỉnh

REFUND được tạo PENDING qua cùng API transactions, có thể thêm original_receipt_id.
Confirm cần đủ tiền thu ròng và quyền; phân bổ hoàn không vượt thu ròng của đơn.
POST /finance/transactions/{id}/fail chỉ dành cho PENDING.
POST /finance/transactions/{id}/reverse ghi đảo CONFIRMED, Body có reason.
Không xóa giao dịch. Đảo thu bị chặn nếu làm hoàn vượt thu.
Giao dịch legacy thu/hoàn xử lý qua /payments và /payments/refunds.

POST /purchasing/orders/1/charges/adjustments:

```json
{"charge_type":"DISCOUNT","amount":"-100000","reason":"Giảm phí dịch vụ","collection_nature":"SERVICE","idempotency_key":"GIAM-PO-1-001"}
```

Loại SURCHARGE dương, DISCOUNT âm, ADJUSTMENT có dấu.
Giảm lớn ở PENDING chờ quản lý khác gọi /charges/{id}/approve.
Các phiên bản cước dùng /purchasing/orders/{id}/freight-finalizations với
shipment_id, amount, version và reason. Cước thay đổi được ghi dòng chênh lệch có lịch sử.

## Hóa đơn và đối soát

POST /documents/invoices/1/order-allocations:

```json
{
  "idempotency_key": "HD-1-PB-001",
  "collection_nature": "SERVICE",
  "allocations": [{"order_id":1,"amount":"100000"}]
}
```

Một hóa đơn nhiều đơn, một đơn nhiều hóa đơn, cùng khách và VND.
Tổng phân bổ không vượt tổng hóa đơn. Hóa đơn lưu bản chụp thông tin khách theo hợp đồng.
Tiền hàng thu hộ mang collection_nature=COLLECTION, phí mang SERVICE.
Không yêu cầu hóa đơn bằng tổng tiền đơn mua; thời điểm và cơ sở lập hóa đơn cần kế toán xác nhận.
Gắn hóa đơn không tạo khoản thu. Điều chỉnh/hủy liên kết bằng /{allocation_id}/void kèm reason.
Sửa hóa đơn không được giảm tổng xuống dưới số đã gắn; hủy hóa đơn giữ liên kết VOID và lịch sử.

GET /customers/5/receivables xem nợ khách và hạn.
GET /finance/receivables?financial_status=OVERDUE xem danh sách lọc theo trạng thái.
POST /finance/reconciliation và GET /finance/reconciliation/exceptions để đối soát nguồn legacy.
Ngoại lệ có thể gán quản lý qua PATCH /finance/reconciliation/exceptions/{source_key}/owner với reason.
Lịch sử giao dịch ở /finance/transactions/{id}/history.
Lịch sử hồ sơ ở /purchasing/orders/{id}/financial-history.

## Kiểm thử và rollback

```bash
CMS_TEST_DATABASE_URL='mysql+asyncmy://USER:PASS@127.0.0.1:PORT/mysql' BE/.venv/bin/python BE/tests/check_receivables.py
FINANCE_POSTMAN=1 CMS_TEST_DATABASE_URL='mysql+asyncmy://USER:PASS@127.0.0.1:PORT/mysql' BE/.venv/bin/python BE/tests/check_receivables.py
```

Script chỉ tạo, kiểm tra và xóa database riêng.
Import Gateway/postman/Logistics-Receivables.postman_collection.json vào Postman
và cấp admin_username/admin_password trong environment. Collection tạo dữ liệu demo.
Không commit thông tin đăng nhập vào collection.

RECEIVABLES_GUARD_ENABLED=false tắt chặn tài chính, sổ vẫn ghi và báo cáo vẫn thấy công nợ.
RECEIVABLES_ENABLED=false tắt API sổ và adapter, trả vận hành về cách trước.
Các giao dịch legacy tiếp tục có ID nguồn, bật lại rồi backfill để kế thừa.
Rollback vận hành bằng cấu hình rồi khởi động lại, không xóa bảng hoặc giao dịch tài chính.
Formal UAT, xác nhận pháp lý và quyết định ghi nhận doanh thu thuộc người phụ trách kế toán.
