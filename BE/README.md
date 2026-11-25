# Backend

FastAPI tại `application.main:app`, cổng 8001, nhận request qua Gateway cổng 8000. MySQL có đúng 23 bảng.

[Hướng dẫn chạy MySQL, BE, Gateway](../README.md) · [Quy trình](../docs/LUONG_HE_THONG.md) · [API và body](../docs/TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md).

```text
application/
  main.py                       # tạo ứng dụng
  application/
    services/                   # hồ sơ, quyền, xuất Excel
    use_cases/
      accounts/                 # đăng ký, login, refresh, logout, hồ sơ
      customers/                # khách hàng
      catalog/                  # sản phẩm có HS
      orders/                   # đặt mua và vận chuyển
      fulfillment/              # kho, kiện và hành trình
      finance/                  # thu, hoàn và số tiền còn thiếu
      documents/                # hợp đồng, tờ khai, hóa đơn
      reports/                  # báo cáo cơ bản
  domain/                       # models, policies, ports
  infrastructure/               # HTTP, DB, security, cấu hình
  di/                           # ghép các thành phần
  tao_quan_tri.py                # ADMIN đầu tiên
scripts/                        # migration quản trị
```

Các cấp thư mục lớn giữ tên English, file nghiệp vụ dùng tiếng Việt không dấu. Đăng ký/đăng nhập/refresh/logout tách thành file riêng. Mỗi request đi theo route → model/quyền → use case → adapter → stored procedure → commit/rollback.

`infrastructure/db/phien_ket_noi.py` tạo engine và session từ `DATABASE_URL`; `thu_tuc.py` chỉ nhận câu CALL. Không có hai cách truy cập DB trong luồng API. [Danh sách procedure](../docs/STORED_PROCEDURES.md).

Tiền dùng DECIMAL. `thanh_toan` là sổ duy nhất: thu/hoàn theo đơn mua hoặc một đơn vận chuyển độc lập. Mỗi đơn mua tối đa một chuyến. Không còn phân bổ tiền, duyệt nợ, đối soát, bảng phí LCC hoặc ủy quyền thương hiệu.

Phần trọng tâm để đọc/demo: [Thanh toán và hóa đơn](../docs/THANH_TOAN_VA_HOA_DON.md).
