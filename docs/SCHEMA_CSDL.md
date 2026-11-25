# Schema hiện tại: 23 bảng

Các nghiệp vụ được lưu vào bảng và cột riêng. Không có bảng JSON dùng chung `ho_so`. View `v_du_lieu_nghiep_vu` chỉ dựng response từ bảng thật, không phải bảng thứ 24. JSON chỉ dùng trong nhật ký thay đổi.

| STT | Bảng | Chức năng và thông tin lưu |
|---|---|---|
| 1 | `nguoi_dung` | Tài khoản nhân viên, mật khẩu băm, vai trò, trạng thái |
| 2 | `ma_lam_moi` | Phiên refresh token, định danh token, thời hạn, thời điểm thu hồi |
| 3 | `khach_hang` | Hồ sơ khách, liên hệ, địa chỉ và SALE phụ trách |
| 4 | `san_pham` | SKU, tên Việt/Anh, HS, giá khai, xuất xứ, đơn vị, nhóm hàng, đóng gói và khách |
| 5 | `don_mua_hang` | Đơn mua, báo giá và liên kết một đơn vận chuyển |
| 6 | `chi_tiet_don_mua` | Sản phẩm, số lượng và giá mua CNY của đơn |
| 7 | `theo_doi_mua_hang` | Tracking shop, hãng vận chuyển, nơi và thời gian cập nhật |
| 8 | `don_hang` | Đơn vận chuyển, người nhận, địa chỉ, cước và trạng thái |
| 9 | `chi_tiet_don_hang` | Mặt hàng và số lượng cần vận chuyển |
| 10 | `kho_hang` | Hai kho cố định: Trung Quốc và Việt Nam |
| 11 | `kien_hang` | Mã vận đơn, kho hiện tại, cân nặng, kích thước, trạng thái |
| 12 | `chi_tiet_kien_hang` | Mặt hàng của đơn nào được đóng bao nhiêu vào kiện |
| 13 | `lich_su_van_chuyen` | Từng lần kiện chuyển trạng thái/kho, người thực hiện và ghi chú |
| 14 | `thanh_toan` | Thu/hoàn trực tiếp, số tiền, phương thức, mã chống trùng và đích đơn |
| 15 | `doi_tac` | Đối tác xuất khẩu, nhập khẩu, hãng vận chuyển, đơn vị khai báo |
| 16 | `thong_tin_xuat_hoa_don` | Thông tin pháp lý xuất hóa đơn của khách, mã số thuế hoặc giấy tờ |
| 17 | `hop_dong` | Hợp đồng, khách xuất hóa đơn, điều khoản, trạng thái xác nhận |
| 18 | `to_khai_hai_quan` | Số tờ khai, đối tác, tỷ giá, cước, bảo hiểm, phí LCC nhập tay và tổng thuế |
| 19 | `chi_tiet_to_khai` | Các dòng hàng có HS, số lượng, trị giá, thuế suất và tiền thuế |
| 20 | `hoa_don` | Hóa đơn gắn hợp đồng, tổng tiền, số chính thức, ngày và trạng thái |
| 21 | `chi_tiet_hoa_don` | Diễn giải dịch vụ/hàng, số lượng, đơn giá, VAT và thành tiền |
| 22 | `hoa_don_to_khai` | Liên kết hóa đơn với tờ khai liên quan |
| 23 | `lich_su_ho_so` | Nhật ký thao tác nghiệp vụ, ai làm, lúc nào, nội dung thay đổi |

## Quan hệ chính

```mermaid
erDiagram
 nguoi_dung ||--o{ khach_hang : phu_trach
 khach_hang ||--o{ san_pham : so_huu
 khach_hang ||--o{ don_mua_hang : dat_mua
 don_mua_hang ||--|{ chi_tiet_don_mua : gom
 don_mua_hang ||--o| don_hang : mot_chuyen
 don_hang ||--|{ chi_tiet_don_hang : gom
 don_hang ||--o{ kien_hang : dong_kien
 kien_hang ||--|{ chi_tiet_kien_hang : gom
 kien_hang ||--o{ lich_su_van_chuyen : theo_doi
 don_mua_hang ||--o{ thanh_toan : thu_hoan
 khach_hang ||--o{ thong_tin_xuat_hoa_don : phap_ly
 thong_tin_xuat_hoa_don ||--o{ hop_dong : ky
 hop_dong ||--o{ hoa_don : lap
 to_khai_hai_quan ||--|{ chi_tiet_to_khai : gom
 hoa_don ||--|{ chi_tiet_hoa_don : gom
 hoa_don ||--o{ hoa_don_to_khai : lien_ket
 to_khai_hai_quan ||--o{ hoa_don_to_khai : lien_ket
```

## Các cột thực tế

### `nguoi_dung`

Tài khoản nhân viên, mật khẩu băm, vai trò, trạng thái.

`ma`, `ten_dang_nhap`, `email`, `ho_ten`, `so_dien_thoai`, `mat_khau_bam`, `vai_tro`, `trang_thai`, `ngay_tao`, `ngay_cap_nhat`.

### `ma_lam_moi`

Phiên refresh token, định danh token, thời hạn, thời điểm thu hồi.

`ma`, `ma_nguoi_dung`, `ma_dinh_danh_token`, `ngay_het_han`, `ngay_thu_hoi`, `ngay_tao`.

### `khach_hang`

Hồ sơ khách, liên hệ, địa chỉ và SALE phụ trách.

`ma`, `ten`, `so_dien_thoai`, `email`, `dia_chi`, `ma_nhan_vien_phu_trach`, `dang_hoat_dong`, `ngay_tao`, `ngay_cap_nhat`.

### `san_pham`

SKU, tên Việt/Anh, HS, giá khai, xuất xứ, đơn vị, nhóm hàng, đóng gói và khách.

`id`, `code`, `status`, `actor_id`, `customer_id`, `name_vi`, `name_en`, `hs_code`, `model`, `description`, `brand`, `declared_price_usd`, `country_code`, `unit`, `category`, `packaging`, `clearance_date`, `label`, `lot_code`, `active`, `created_at`, `updated_at`.

### `don_mua_hang`

Đơn mua, báo giá và liên kết một đơn vận chuyển.

`id`, `code`, `status`, `actor_id`, `customer_id`, `kind`, `note`, `last_status_note`, `quote_cny_to_vnd`, `quote_purchasing_fee_vnd`, `quote_shipping_fee_vnd`, `quote_goods_cny`, `quote_goods_vnd`, `quote_total_vnd`, `quote_note`, `shipment_id`, `created_at`, `updated_at`.

### `chi_tiet_don_mua`

Sản phẩm, số lượng và giá mua CNY của đơn.

`purchase_id`, `line_no`, `product_id`, `name`, `quantity`, `unit_price_cny`, `note`.

### `theo_doi_mua_hang`

Tracking shop, hãng vận chuyển, nơi và thời gian cập nhật.

`id`, `code`, `status`, `actor_id`, `customer_id`, `purchase_id`, `tracking_code`, `carrier`, `tracking_status`, `occurred_at`, `location`, `note`, `created_at`, `updated_at`.

### `don_hang`

Đơn vận chuyển, người nhận, địa chỉ, cước và trạng thái.

`ma`, `ma_don`, `ma_khach_hang`, `nguoi_tao`, `ten_nguoi_nhan`, `sdt_nguoi_nhan`, `dia_chi_nguoi_nhan`, `phi_van_chuyen`, `trang_thai`, `ghi_chu`, `ngay_tao`, `ngay_cap_nhat`.

### `chi_tiet_don_hang`

Mặt hàng và số lượng cần vận chuyển.

`ma`, `ma_don_hang`, `ten_san_pham`, `so_luong`, `ghi_chu`.

### `kho_hang`

Hai kho cố định: Trung Quốc và Việt Nam.

`ma`, `ma_kho`, `ten`, `dia_chi`, `ma_quoc_gia`, `dang_hoat_dong`.

### `kien_hang`

Mã vận đơn, kho hiện tại, cân nặng, kích thước, trạng thái.

`ma`, `ma_don_hang`, `ma_van_don`, `ma_kho_hang`, `khoi_luong_kg`, `chieu_dai_cm`, `chieu_rong_cm`, `chieu_cao_cm`, `trang_thai`, `ngay_tao`, `ngay_cap_nhat`.

### `chi_tiet_kien_hang`

Mặt hàng của đơn nào được đóng bao nhiêu vào kiện.

`ma`, `ma_kien_hang`, `ma_chi_tiet_don_hang`, `so_luong`.

### `lich_su_van_chuyen`

Từng lần kiện chuyển trạng thái/kho, người thực hiện và ghi chú.

`ma`, `ma_kien_hang`, `ma_kho_hang`, `trang_thai`, `ghi_chu`, `nguoi_tao`, `ngay_tao`.

### `thanh_toan`

Thu/hoàn trực tiếp, số tiền, phương thức, mã chống trùng và đích đơn.

`ma`, `ma_don_hang`, `ma_don_mua`, `so_tien`, `loai_giao_dich`, `phuong_thuc`, `ma_tham_chieu`, `nguoi_tao`, `ngay_tao`.

### `doi_tac`

Đối tác xuất khẩu, nhập khẩu, hãng vận chuyển, đơn vị khai báo.

`id`, `code`, `status`, `actor_id`, `customer_id`, `name`, `english_name`, `contact`, `phone`, `partner_type`, `tax_code`, `address`, `english_address`, `note`, `sale_id`, `created_at`, `updated_at`.

### `thong_tin_xuat_hoa_don`

Thông tin pháp lý xuất hóa đơn của khách, mã số thuế hoặc giấy tờ.

`id`, `code`, `status`, `actor_id`, `customer_id`, `name`, `party_type`, `tax_code`, `identity_number`, `representative`, `district`, `address`, `note`, `created_at`, `updated_at`.

### `hop_dong`

Hợp đồng, khách xuất hóa đơn, điều khoản, trạng thái xác nhận.

`id`, `code`, `status`, `actor_id`, `customer_id`, `invoice_customer_id`, `title`, `issued_on`, `valid_until`, `terms`, `issuer_name`, `issuer_tax_code`, `issuer_address`, `note`, `last_status_note`, `customer_snapshot_name`, `customer_snapshot_party_type`, `customer_snapshot_tax_code`, `customer_snapshot_representative`, `customer_snapshot_address`, `created_at`, `updated_at`.

### `to_khai_hai_quan`

Số tờ khai, đối tác, tỷ giá, cước, bảo hiểm, phí LCC nhập tay và tổng thuế.

`id`, `code`, `status`, `actor_id`, `customer_id`, `lot_code`, `clearance_date`, `exporter_id`, `importer_id`, `usd_to_vnd`, `freight_usd`, `insurance_usd`, `lcc_vnd`, `note`, `created_at`, `updated_at`.

### `chi_tiet_to_khai`

Các dòng hàng có HS, số lượng, trị giá, thuế suất và tiền thuế.

`customs_id`, `line_no`, `product_id`, `name`, `name_en`, `hs_code`, `unit`, `model`, `quantity`, `unit_value_usd`, `import_duty_pct`, `vat_pct`, `goods_usd`, `allocated_freight_insurance_usd`, `customs_value_vnd`, `import_duty_vnd`, `vat_vnd`.

### `hoa_don`

Hóa đơn gắn hợp đồng, tổng tiền, số chính thức, ngày và trạng thái.

`id`, `code`, `status`, `actor_id`, `customer_id`, `contract_id`, `note`, `last_status_note`, `official_number`, `issued_on`, `customer_snapshot_name`, `customer_snapshot_party_type`, `customer_snapshot_tax_code`, `customer_snapshot_representative`, `customer_snapshot_address`, `created_at`, `updated_at`.

### `chi_tiet_hoa_don`

Diễn giải dịch vụ/hàng, số lượng, đơn giá, VAT và thành tiền.

`invoice_id`, `line_no`, `description`, `quantity`, `unit_price_vnd`, `vat_pct`.

### `hoa_don_to_khai`

Liên kết hóa đơn với tờ khai liên quan.

`invoice_id`, `line_no`, `customs_id`, `number`, `lot_code`, `snapshot_customs_value_vnd`, `snapshot_import_duty_vnd`, `snapshot_vat_vnd`, `snapshot_tax_vnd`, `snapshot_lcc_vnd`, `snapshot_tax_plus_lcc_vnd`, `snapshot_goods_usd`.

### `lich_su_ho_so`

Nhật ký thao tác nghiệp vụ, ai làm, lúc nào, nội dung thay đổi.

`id`, `entity`, `record_id`, `actor_id`, `action`, `payload`, `created_at`.

## Phần đã bỏ

Các bảng công nợ nâng cao đã bỏ trước đó: `lien_ket_van_chuyen`, `khoan_phai_thu`, `giao_dich_tien`, `phan_bo_thanh_toan`, `duyet_cong_no`, `phan_bo_hoa_don`, `chinh_sach_cong_no`, `ngoai_le_doi_soat`, `uy_quyen_thuong_hieu`, `bang_phi_lcc`, `quyen_duyet_chung_tu`.

Dữ liệu các phần đã bỏ được lưu trong backup riêng trước migration. Mã thương hiệu tự do và phí LCC nhập tay trên tờ khai vẫn có; không còn phân hệ ủy quyền thương hiệu hoặc bảng tra phí tự động.

Bản 23 bảng bỏ thêm `quoc_gia`, `don_vi_tinh`, `nhom_san_pham`, `quy_cach_dong_goi`. Đơn vị, nhóm và đóng gói được chuyển thành tên lưu trực tiếp ở sản phẩm. Mã xuất xứ vẫn lưu ở `country_code`.

Bản hiện tại bỏ thêm `bo_dem_chung_tu` và `tep_dinh_kem`. ID tự tăng bằng AUTO_INCREMENT riêng ở từng bảng nghiệp vụ; mã hợp đồng mới dùng UUID. ID/mã chứng từ cũ được giữ nguyên. Không còn các cột attachment_id trong hợp đồng/hóa đơn.
