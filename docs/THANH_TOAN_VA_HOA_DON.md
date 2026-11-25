# Phần trọng tâm: thanh toán và hóa đơn

Sản phẩm chỉ có một bảng `san_pham`: tên, HS, xuất xứ, đơn vị, nhóm và đóng gói được nhập trực tiếp. Kho chỉ gồm hai lựa chọn tạo sẵn: Trung Quốc và Việt Nam. Phần đặt mua/vận chuyển cung cấp dữ liệu đơn và hành trình cho luồng mô phỏng.

## Thanh toán: khách còn thiếu bao nhiêu?

```mermaid
flowchart LR
 A[Đơn mua đã báo giá] --> B[Tổng tiền hàng + mua hộ + vận chuyển]
 B --> C[Ghi từng lần thu hoặc hoàn]
 C --> D[Đã thu ròng = tổng thu - tổng hoàn]
 D --> E[Còn thiếu hoặc cần hoàn]
 E --> F[Đủ tiền + giao đủ hàng thì hoàn tất đơn]
```

1. GET `/purchasing/orders/{purchase_id}/payment-summary`: tổng phải thu, đã thu, đã hoàn, còn thiếu.
2. POST `/purchasing/orders/{purchase_id}/payments` để ghi thu ngay:

```json
{"amount":"10000000","method":"BANK_TRANSFER","reference_code":"THU-001"}
```

3. Có thể thu nhiều lần. Ví dụ tổng 17.600.000, thu 10.000.000 thì còn 7.600.000.
4. POST `/purchasing/orders/{purchase_id}/refunds` cùng dạng body để ghi hoàn, dùng mã tham chiếu mới. Không hoàn quá số đã thu ròng.
5. GET `/payments?purchase_id=1` xem lịch sử. ADMIN/MANAGER ghi tiền; SALE chỉ xem trong phạm vi khách mình.

Số tiền dùng DECIMAL, chống ghi trùng bằng `reference_code`, không thêm bước phân bổ hoặc duyệt công nợ. File logic: `BE/application/application/use_cases/finance/thanh_toan.py`; DB lưu ở `thanh_toan`, tính tổng bằng thủ tục trong `sql/cms_logistics_payments.sql`.

## Hóa đơn: chứng từ ghi những khoản nào?

```mermaid
flowchart LR
 A[Hồ sơ xuất hóa đơn của khách] --> B[Hợp đồng đã được khách trả hoặc lưu trữ]
 B --> C[Hóa đơn nháp: các dòng hàng/dịch vụ]
 C --> D[Tính thành tiền, VAT và tổng cộng]
 D --> E[Nhập số và ngày phát hành]
 E --> F[OFFICIAL → SENT_TO_CUSTOMER → COMPLETED]
```

1. Tạo thông tin xuất hóa đơn cho khách và hợp đồng. Đây là thông tin pháp lý/chứng từ, không tạo tài khoản khách hàng.
2. POST `/documents/invoices` với ID hợp đồng và các dòng hóa đơn. Có thể liên kết tờ khai qua `customs_entry_ids`; nếu không cần thì bỏ trường này.

```json
{
  "contract_id": 1,
  "items": [
    {"description":"Phí dịch vụ","quantity":1,"unit_price_vnd":"100000","vat_pct":"8"}
  ]
}
```

3. BE tính tiền trước VAT = 100.000, VAT = 8.000, tổng = 108.000 VND. Các con số này chỉ minh họa phép tính.
4. Hóa đơn nháp được sửa hoặc hủy có lý do. Muốn chuyển OFFICIAL cần số hóa đơn và ngày phát hành.
5. ADMIN/MANAGER xác nhận chính thức và hoàn tất; SALE chuẩn bị và gửi chứng từ của khách mình. Sau khi chính thức không sửa nội dung hóa đơn qua API.

File logic: `BE/application/application/use_cases/documents/chung_tu.py`; phép tính ở `application/services/tinh_tri_gia.py`; dữ liệu nằm trong `hoa_don`, `chi_tiet_hoa_don`, tùy chọn liên kết `hoa_don_to_khai`.

**Hóa đơn và thanh toán có hai nhiệm vụ khác nhau:** hóa đơn ghi nội dung và giá trị chứng từ; sổ thu/hoàn xác định khách thực tế đã trả bao nhiêu. Tạo hoặc hoàn tất hóa đơn không tự thêm tiền vào sổ. Bản mô phỏng không kết nối ngân hàng, không phát hành hóa đơn điện tử thật.

Tất cả URL trên dùng tiền tố `http://127.0.0.1:8000` và Bearer token. Thay các ID mẫu bằng ID response thực tế. [Toàn bộ API/body/file](TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md) · [23 bảng](SCHEMA_CSDL.md).
