# Backend cms_logistics

Xem [hướng dẫn hiện tại](../README.md) và [API](../docs/API_BUOI_1.md).

Entrypoint: `app.main:app`, cổng 8001. Cấu hình `.env` trỏ tới `cms_logistics`.
Cài procedure bằng cách chạy `../sql/cms_logistics_procedures.sql`, rồi
`../sql/cms_logistics_customers.sql`, `../sql/cms_logistics_orders.sql`,
`../sql/cms_logistics_fulfillment.sql`, `../sql/cms_logistics_payments.sql` trong MySQL Workbench.

Backend được tổ chức theo các lớp ứng dụng, domain và hạ tầng.

```text
BE/app/
  main.py                         Điểm chạy Uvicorn
  di/                             Tạo ứng dụng và nối các adapter
  application/
    services/                     Xử lý chung cho nhiều use case
    use_cases/                    Phiên, hồ sơ, tài khoản, khách, đơn, kho, kiện, phí, báo cáo
  domain/
    models/                       Schema và validation
    policies/                     Quyền của hồ sơ theo vai trò
    ports/                        Hợp đồng cho xác thực và stored procedure
    exceptions.py                 Lỗi nghiệp vụ
  infrastructure/
    config.py                     Cấu hình
    db/                           Adapter MySQL và vòng đời của session
    http/                         Middleware, dependencies, routes và xử lý HTTP
    security/                     Argon2id và JWT
```

Một request đi qua `infrastructure/http/routes/`, gọi nghiệp vụ trong
`application/use_cases/`, rồi dùng cổng procedure để đọc hoặc ghi MySQL.
`app/bootstrap_admin.py` là điểm chạy CLI tạo ADMIN đầu tiên.

Kiểm thử từ gốc repo: `BE/.venv/bin/python Gateway/integration/check_flow.py BE`.

Kiểm thử đơn/MySQL tạm/Postman: `BE/.venv/bin/python BE/tests/check_orders.py --postman` (từ gốc repo).

Kiểm thử kho/kiện: `BE/.venv/bin/python BE/tests/check_fulfillment.py --postman` (từ gốc repo).

Kiểm thử thu/hoàn: `BE/.venv/bin/python BE/tests/check_payments.py --postman` (từ gốc repo).
