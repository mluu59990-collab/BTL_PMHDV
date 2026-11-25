> Tài liệu lịch sử của phân hệ công nợ nâng cao đã bỏ. Bản hiện tại: [thu/hoàn đơn giản](../THANH_TOAN_CONG_NO.md), [29 bảng](../SCHEMA_CSDL.md).

# Audit thanh toán và công nợ

Đối chiếu ngày 24/11/2026 với source và kế hoạch người dùng cung cấp.

| Hiện có | Đích triển khai |
|---|---|
| Đơn mua trong ho_so, entity=purchase_orders, trạng thái DRAFT…COMPLETED | Giữ luồng, thêm trạng thái tài chính được tính từ sổ |
| Báo giá data.quote gồm goods_vnd, purchasing_fee_vnd, shipping_fee_vnd | Chỉ chốt khoản phải thu khi SUBMITTED, lịch sử thay đổi cước bằng phiên bản và chênh lệch |
| ho_so.shipment_id nối một vận chuyển | Thêm bảng liên kết hỗ trợ nhiều vận chuyển của cùng đơn; giữ shipment_id đầu cho tương thích |
| thanh_toan chỉ thu/hoàn phí vận chuyển | Mirror vào sổ thu/hoàn theo source legacy duy nhất; mọi điểm ghi cũ đồng bộ trong cùng giao dịch |
| sp_record_payment giới hạn thu bằng phí vận chuyển | Giữ API cho vận chuyển riêng, dùng /finance/transactions cho toàn đơn |
| COMPLETED chỉ kiểm tra shop tracking, CN/VN, DELIVERED | Thêm guard dùng chung cho đường PATCH hiện hành và API complete |
| Invoice trong ho_so liên kết contract | Thêm phân bổ nhiều hóa đơn/nhiều đơn, cùng khách, không vượt tổng hóa đơn |
| ADMIN/MANAGER ngang quyền, SALE theo khách phụ trách | Giữ yêu cầu đã chốt của người dùng; quản lý thu/hoàn/duyệt, SALE xem và đề nghị trả sau |
| Repo có Backend/Gateway và MySQL, không có frontend | Thêm giao diện công nợ cơ bản qua /finance/ui và API xác thực của repo |

## Quan hệ hiện tại

```mermaid
flowchart LR
  KH[khach_hang] --> PO[ho_so: purchase_orders]
  PO -->|shipment_id| DH[don_hang]
  DH --> TT[thanh_toan]
  KH --> HD[ho_so: contracts]
  HD --> INV[ho_so: invoices]
```

## Quyết định cho bản mô phỏng

- VND, DECIMAL, giữ hai chữ số như repo; tỷ giá báo giá chốt bởi SALE.
- Mua hộ thu phí, tiền hàng là khoản thu hộ; không suy ra doanh thu hay tự phát hành pháp lý.
- Mặc định thu đủ trước hoàn tất; yêu cầu thu trước mua/giao là cấu hình độc lập, mặc định tắt.
- Công nợ chỉ do quản lý duyệt, có hạn mức và ngày đến hạn. Hạn mức cấp khách dùng chung tổng nợ khách.
- Một vận chuyển thuộc một đơn mua, một đơn mua có thể có nhiều vận chuyển. Không tự phân cước một vận chuyển cho nhiều khách.
- Có ngưỡng maker/checker cấu hình cho hoàn/điều chỉnh. Không tự tạo nhân viên để duyệt hộ.
- Reconciliation chạy theo yêu cầu và khi đọc summary, có CLI để chạy lại; cùng database không cần outbox.
- Tài chính, trạng thái giao hàng và hóa đơn độc lập. Tiền thừa cần xử lý; không đánh dấu tất toán.
- Khi đổi giá cước đã chốt, bổ sung chênh lệch và nguồn/version; không sửa giao dịch đã xác nhận.
- Hoàn tiền có thể tham chiếu khoản thu gốc. Đảo khoản thu bị chặn nếu làm tổng hoàn vượt thu.
- Lịch sử dùng lich_su_ho_so hiện có.
- Công việc pháp lý về doanh thu/thuế và UAT của kế toán do người dùng xác nhận sau khi thử bản mô phỏng.

## API dự kiến

Giữ /purchasing/orders và /documents/invoices.
Thêm /purchasing/orders/{id}/financial-summary, /charges, /charges/adjustments,
/financial-policy, /shipments, /complete.
Thêm /finance/transactions với confirm, allocations, reverse, fail.
Thêm /finance/credit-approvals với approve/revoke, /finance/reconciliation,
/customers/{id}/receivables và /documents/invoices/{id}/order-allocations.
Không thay POST /payments đang dùng cho thu phí vận chuyển.

## Thay đổi và kiểm thử

Thêm các bảng tiếng Việt cho khoản phải thu, giao dịch, phân bổ, duyệt công nợ,
liên kết hóa đơn, nhiều vận chuyển, chính sách và ngoại lệ.
Mọi cập nhật tiền dùng khóa khách hàng để tuần tự hóa phân bổ của cùng khách,
unique nguồn và idempotency key chống retry. Giao dịch được commit nguyên tử cùng audit.

Kiểm thử số dư 22 triệu còn 900 nghìn, import lại, concurrent allocation, pending,
hoàn/đảo, nhiều vận chuyển, điều chỉnh cước, thu thừa, khách khác, credit quá hạn,
guard qua API cũ, hóa đơn nhiều đơn, giới hạn hóa đơn và quyền ba vai trò.
Giữ test Gateway và điều chỉnh test CMS để trả tiền trước khi hoàn tất.

## Rủi ro và rollout

Các đơn đã COMPLETED nhưng còn thiếu được giữ vận hành và hiển thị nợ trong báo cáo.
Migration thêm bảng, backfill lặp lại; không xóa giao dịch cũ.
Bật đọc/ghi sổ qua feature flag; tắt guard để quay lại luồng vận hành nếu cần,
không xóa giao dịch hoặc khôi phục backup đè các giao dịch mới.
Dữ liệu vận chuyển chưa có đơn mua được báo ngoại lệ, không tự suy đoán liên kết.


## Kết quả triển khai

| Ticket | Tệp chính và bằng chứng | Rollback |
|---|---|---|
| FIN-00 | Tài liệu audit này và inventory docs/LUONG_HE_THONG.md | Chỉ là tài liệu |
| FIN-01, FIN-03 | nghiep_vu/du_lieu/tai_chinh/cong_no.py, ung_dung/ca_su_dung/tai_chinh/cong_no.py; Decimal, charge nguồn/version | Tắt RECEIVABLES_ENABLED |
| FIN-02 | sql/cms_logistics_receivables.sql; chạy hai lần trên schema tạm và Docker | Giữ bảng, tắt module |
| FIN-04, FIN-05 | transactions/allocations và adapter payments.py; test retry và concurrent allocation | Giữ lịch sử, backfill lại khi bật |
| FIN-06 | application/doi_soat_cong_no.py; dry-run và đối soát lặp lại | Không xóa nguồn legacy |
| FIN-07 | dinh_tuyen/tai_chinh/cong_no.py, static/receivables.html; test UI Chrome desktop/mobile | Tắt module, giữ API cũ |
| FIN-08, FIN-09 | credit/policy và guard trong purchasing.py, packages.py, orders.py | RECEIVABLES_GUARD_ENABLED=false |
| FIN-10 | phan_bo_hoa_don và bảo vệ sửa/hủy invoice | Void liên kết có lý do |
| FIN-11 | receivables khách, lọc trạng thái và exceptions có owner | Giữ sổ gốc |
| FIN-12 | Docker nâng cấp, snapshot trước migration, dry-run/backfill/HTTP kiểm tra | Feature flags, restart, không xóa phiếu |

### Kiểm thử thực hiện

- 227 request Gateway → Backend → MySQL trong database tạm; 20 tình huống T01–T20
  và kiểm tra bổ sung fail, reverse, lịch sử, báo cáo và phân quyền.
- Postman CLI thực hiện 14 request, 21 assertion, 0 lỗi trên HTTP server thật
  nối database tạm. Collection được lưu trong Gateway/postman.
- Test Gateway: 24 test qua. Ruff và git diff --check qua.
- Chrome headless: đăng nhập, xem số dư thực, desktop và viewport mobile không tràn ngang.
- MySQL Docker: migration chạy lặp không mất dữ liệu, backfill hai lần không tăng số dòng.

### Dữ liệu demo sau nâng cấp

Đơn mua 1 có tổng 87.600.000 VND, kế thừa 80.000 VND đã thu ở vận chuyển,
còn nợ 87.520.000 VND. Đơn đã COMPLETED trước nâng cấp được giữ trạng thái,
xuất hiện ở danh sách công nợ và ngoại lệ; không suy đoán thêm tiền đã thu.
Hiện có một giao dịch mirror, một phân bổ, ba khoản phải thu và 0 lệch legacy.

### Giới hạn xác nhận

Triển khai theo mô hình mua hộ VND và quyền ADMIN/MANAGER ngang nhau mà người dùng đã chốt.
Phát hành pháp lý, ghi nhận doanh thu/thuế, sao kê ngân hàng, xác nhận UAT của
kế toán và kiểm thử khôi phục backup trên hạ tầng khác cần người vận hành xác nhận.
Khôi phục vận hành được kiểm soát bằng feature flags, không rollback bằng cách xóa giao dịch.
