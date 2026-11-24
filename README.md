# Logistics — database cms_logistics

Luồng hiện tại: Postman / Frontend → Gateway :8000 → BE :8001 → MySQL.
Luồng vận chuyển dùng stored procedure với 10 bảng tiếng Việt. Ba phân hệ CMS mở rộng dùng thêm 5 bảng tiếng Việt. Tên trường JSON vẫn là `id`,
`username`, `full_name`, `role`, `status` để giữ tương thích client.

## Chạy lại trên máy đã cấu hình

Bật MySQL trước. Từ gốc repo, mở hai Terminal:

```bash
cd BE && DEBUG=false .venv/bin/python -m uvicorn application.khoi_dong:app --host 127.0.0.1 --port 8001 --reload
```

```bash
cd Gateway && .venv/bin/python -m uvicorn gateway_app.khoi_dong:app --host 127.0.0.1 --port 8000 --reload
```

Kiểm tra: `curl http://127.0.0.1:8000/health`.

## Cài đặt lần đầu

1. Tạo database `cms_logistics` trong MySQL (utf8mb4). Nếu chưa có bảng, chạy
   `sql/cms_logistics_schema.sql` trong database này. File chỉ có cấu trúc, không có tài khoản mẫu.
2. Cài thư viện trong BE và Gateway: `python3 -m venv .venv`, rồi
   `.venv/bin/python -m pip install -r requirements.txt` ở mỗi thư mục.
3. Tạo `.env` từ `.env.example` nếu chưa có. BE dùng
   `DATABASE_URL=mysql+asyncmy://USER:PASSWORD@127.0.0.1:3306/cms_logistics`.
   Hai bên dùng cùng `JWT_SECRET_KEY` và cùng `GATEWAY_SHARED_SECRET`;
   hai loại khóa phải khác nhau, mỗi khóa ít nhất 32 ký tự.
4. Mở `sql/cms_logistics_procedures.sql` trong MySQL Workbench và chạy toàn bộ
   rồi chạy `sql/cms_logistics_customers.sql`, `sql/cms_logistics_orders.sql`,
   `sql/cms_logistics_fulfillment.sql`, `sql/cms_logistics_payments.sql` và
   `sql/cms_logistics_reports.sql` để cài stored procedure cho `cms_logistics`.
   Các file procedure không thêm bảng hoặc dữ liệu mẫu.
   API đăng ký tạo CUSTOMER. Để tạo ADMIN đầu tiên, chạy từ gốc repo:

   ```bash
   cd BE
   .venv/bin/python -m application.tao_quan_tri --username admin --full-name "Quản trị viên"
   ```

   Lệnh dùng database trong `BE/.env` và hỏi mật khẩu trong terminal. Nếu database
   đã có ADMIN, lệnh sẽ báo lỗi và giữ nguyên tài khoản hiện có.

   Các file SQL thuộc schema trước đây được lưu riêng trong `sql/legacy/`.

## Sản phẩm, Đặt hàng và Chứng từ

Xem [hướng dẫn CMS](docs/CMS_ERP_API.md) để cài migration `sql/cms_logistics_erp.sql`,
chạy ba luồng nghiệp vụ và kiểm thử bằng `BE/tests/check_cms.py`.

## Thanh toán và công nợ

Module tài chính thêm 8 bảng, database đầy đủ có 23 bảng.
Volume MySQL Docker cũ cần nạp sql/cms_logistics_receivables.sql, chạy lại an toàn.
Giao diện ở http://127.0.0.1:8000/finance/ui.
Đọc [hướng dẫn thanh toán toàn đơn](docs/THANH_TOAN_CONG_NO.md) để test và backfill dữ liệu.
Bộ kiểm thử gồm BE/tests/check_receivables.py và collection
Gateway/postman/Logistics-Receivables.postman_collection.json.

## Tài khoản và nghiệp vụ

Ba vai trò là ADMIN, MANAGER (Quản lý) và SALE. ADMIN và MANAGER có cùng quyền.
ADMIN hoặc Quản lý tạo tài khoản nội bộ bằng `POST /auth/register` có Bearer token.
Khách hàng là hồ sơ liên hệ. SALE tự thêm khách rồi tạo báo giá, xác nhận mua và tạo vận chuyển.
SALE chỉ được xem và xử lý dữ liệu trong phạm vi khách phụ trách.
Đăng nhập, làm mới và đăng xuất lần lượt dùng /auth/login, /auth/refresh, /auth/logout.

SALE tạo đơn vận chuyển trực tiếp từ đơn mua bằng
`POST /purchasing/orders/{id}/shipment`. Nhập người nhận một lần, server lấy dòng hàng
và phí từ báo giá, tạo và liên kết hai đơn trong cùng giao dịch.

Database cũ cần chạy `sql/cms_logistics_staff_roles.sql` trước khi cài lại procedure.
Các tài khoản vai trò cũ chuyển thành SALE khóa để quản lý xét lại quyền.
Chi tiết và tất cả URL API xem [luồng hệ thống](docs/LUONG_HE_THONG.md).
Ví dụ body từng phân hệ xem [hướng dẫn CMS](docs/CMS_ERP_API.md).

## Postman và kiểm thử

Import `Gateway/postman/Logistics-Gateway.postman_collection.json`.
Điền mật khẩu tài khoản thực tế trong collection; collection tạo dữ liệu thử khi chạy.
Kiểm thử Gateway và luồng Gateway → BE (DB giả lập):

```bash
BE/.venv/bin/python -m pip install -r BE/requirements-dev.txt
BE/.venv/bin/python Gateway/integration/check_flow.py BE
BE/.venv/bin/python BE/tests/check_customers.py
BE/.venv/bin/python BE/tests/check_orders.py --postman
BE/.venv/bin/python BE/tests/check_fulfillment.py --postman
BE/.venv/bin/python BE/tests/check_payments.py --postman
cd Gateway && ../BE/.venv/bin/python -m pytest tests -q
```

Bộ test khách hàng tạo DB MySQL tạm cùng 10 bảng, kiểm tra quyền và tự xóa DB tạm;
cần quyền CREATE/DROP DATABASE và CREATE ROUTINE. Bộ test CRM/catalog cũ đã được xóa. Runner MySQL `BE/checks` và các script
`BE/scripts` hiện không còn trong workspace.

## MySQL Docker tùy chọn

`docker compose -f BE/docker-compose.yml up -d` dùng cổng **3307**.
MySQL local đang được sử dụng trên máy là cổng **3306**.
Docker chỉ chạy SQL khởi tạo khi volume mới/rỗng; volume cũ không tự cập nhật.
Không xóa volume chứa dữ liệu. Muốn dùng Docker, kiểm tra schema và đổi URL sang 3307.

API khách hàng chi tiết và luồng code: [docs/CUSTOMERS_API.md](docs/CUSTOMERS_API.md).

API đơn vận chuyển và luồng code: [docs/ORDERS_API.md](docs/ORDERS_API.md).

Kho/kiện/lịch sử và luồng test: [docs/FULFILLMENT_API.md](docs/FULFILLMENT_API.md).

Thu/hoàn phí và số dư: [docs/PAYMENTS_API.md](docs/PAYMENTS_API.md).

API báo cáo và ví dụ request: [docs/REPORTS_API.md](docs/REPORTS_API.md).

## Kiểm tra chất lượng code

Chạy từ gốc repo sau khi cài `BE/requirements-dev.txt`:

```bash
BE/.venv/bin/python -m ruff check BE Gateway
BE/.venv/bin/python -m ruff format --check BE Gateway
BE/.venv/bin/python -m pytest
```

Cấu hình lint/format và đường dẫn pytest nằm trong `pyproject.toml`.
Các runner `BE/tests/check_*.py` dùng chung `BE/tests/support.py` để đọc SQL,
chuyển request qua Gateway và chạy Postman trên database tạm.
Collection đang dùng nằm trong `Gateway/postman/`; script sinh collection Buổi 1 cũ
đã được bỏ vì chứa API tỷ giá/biểu phí không còn trong phạm vi 10 bảng.
