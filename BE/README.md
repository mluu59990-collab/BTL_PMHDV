# Backend cms_logistics

Xem [hướng dẫn hiện tại](../README.md) và [API](../docs/API_BUOI_1.md).

Entrypoint: `application.khoi_dong:app`, cổng 8001. Cấu hình `.env` trỏ tới `cms_logistics`.
Cài procedure bằng cách chạy `../sql/cms_logistics_procedures.sql`, rồi
`../sql/cms_logistics_customers.sql`, `../sql/cms_logistics_orders.sql`,
`../sql/cms_logistics_fulfillment.sql`, `../sql/cms_logistics_payments.sql` trong MySQL Workbench.

Backend được tổ chức theo các lớp ứng dụng, domain và hạ tầng.

```text
BE/application/
  khoi_dong.py
  di/
    ket_noi.py
    ha_tang.py
  application/
    services/
    use_cases/
      accounts/
      customers/
        khach_hang.py
      catalog/
        san_pham.py
      orders/
        don_hang.py
        dat_mua.py
      fulfillment/
      finance/
        thanh_toan.py
        cong_no.py
      documents/
        chung_tu.py
      reports/
  domain/
    models/                       Nhóm dữ liệu theo nghiệp vụ
    policies/
    ports/
  infrastructure/
    cau_hinh.py
    db/
    http/
      routes/                     Nhóm route theo nghiệp vụ
      static/
        cong_no.html
      xac_thuc.py
      may_chu.py
    security/
  core/
```

Một request đi qua `infrastructure/http/routes/`, gọi nghiệp vụ trong
`application/use_cases/`, rồi dùng cổng procedure để đọc hoặc ghi MySQL.
`application/tao_quan_tri.py` là điểm chạy CLI tạo ADMIN đầu tiên.

Kiểm thử từ gốc repo: `BE/.venv/bin/python Gateway/integration/check_flow.py BE`.

Kiểm thử đơn/MySQL tạm/Postman: `BE/.venv/bin/python BE/tests/check_orders.py --postman` (từ gốc repo).

Kiểm thử kho/kiện: `BE/.venv/bin/python BE/tests/check_fulfillment.py --postman` (từ gốc repo).

Kiểm thử thu/hoàn: `BE/.venv/bin/python BE/tests/check_payments.py --postman` (từ gốc repo).


Các use case được nhóm theo nghiệp vụ trong `application/use_cases/`.
Sản phẩm nằm ở `catalog/san_pham.py`, đặt mua ở `orders/dat_mua.py`,
chứng từ ở `documents/chung_tu.py`, thanh toán và công nợ ở `finance/`.
Các use case hồ sơ gọi cổng `CmsStore`, do adapter SQLAlchemy
`ha_tang/co_so_du_lieu/luu_ho_so.py` thực thi với dữ liệu trong `sql/cms_logistics_erp.sql`.
Xem [hướng dẫn CMS](../docs/CMS_ERP_API.md).
