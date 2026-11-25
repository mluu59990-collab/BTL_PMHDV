# Kho và kiện

Hai kho CN/VN được tạo sẵn. ADMIN/MANAGER đóng kiện và cập nhật hành trình. SALE xem dữ liệu trong phạm vi khách mình. Mã quốc gia của kho mô phỏng là CN hoặc VN.

1. GET `/warehouses` lấy ID kho Trung Quốc và Việt Nam; không có API tạo/sửa/xóa kho.
2. Xác nhận đơn vận chuyển thành CONFIRMED.
3. POST `/packages`: `order_id`, cân nặng, kích thước và `items` chứa `order_item_id`, `quantity`.
4. PATCH `/packages/{package_id}/status` theo luồng dưới đây. Khi IN_WAREHOUSE phải truyền `warehouse_id`.

```mermaid
flowchart LR
 A[CREATED] --> B[IN_WAREHOUSE tại CN]
 B --> C[IN_TRANSIT]
 C --> D[IN_WAREHOUSE tại VN]
 D --> E[IN_TRANSIT]
 E --> F[DELIVERED]
```

Không được đóng vượt số lượng mặt hàng. Hệ thống lưu từng mốc vào `lich_su_van_chuyen`, cập nhật kho hiện tại của kiện và suy ra trạng thái đơn khi đủ hàng. GET `/packages/{package_id}/history` xem lại hành trình. Thanh toán toàn bộ được kiểm tra khi hoàn tất đơn mua.

[URL đầy đủ, quyền, body và file code](TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md).
