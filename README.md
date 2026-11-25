# Mô phỏng đặt mua hàng và vận chuyển

Repo dùng **23 bảng MySQL**, Backend FastAPI và Gateway. Luồng chính: nhân viên đăng nhập → khách hàng → sản phẩm có HS → đơn mua/báo giá → mua hàng → một đơn vận chuyển → kho/kiện → giao hàng → kiểm tra đủ tiền; có hợp đồng, tờ khai và hóa đơn.

- [Luồng hoạt động và phân quyền](docs/LUONG_HE_THONG.md)
- [23 bảng, chức năng và các cột](docs/SCHEMA_CSDL.md)
- [Toàn bộ API, URL, body và file xử lý](docs/TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md)
- [Thu/hoàn toàn bộ tiền đơn](docs/THANH_TOAN_CONG_NO.md)
- [Stored procedure](docs/STORED_PROCEDURES.md)

## Chạy MySQL bằng Docker

Từ thư mục gốc repo:

```bash
docker compose -f BE/docker-compose.yml up -d db
docker compose -f BE/docker-compose.yml ps
```

MySQL mở cổng **3307** trên máy, database `cms_logistics`. Cấu hình `BE/.env` theo `BE/.env.example`; với cấu hình Docker mặc định dùng `DATABASE_URL=mysql+asyncmy://cms:cms@127.0.0.1:3307/cms_logistics`. Nếu đã đặt `MYSQL_PASSWORD` khác thì dùng đúng mật khẩu của volume đang chạy.

Các script trong `sql/` tự nạp theo thứ tự mount trong compose khi volume mới. Volume cũ không tự chạy lại script và không đổi mật khẩu theo biến môi trường mới.

## Cấu hình và chạy Backend

Cần Python 3.11 trở lên. Tạo `.env` từ `.env.example` nếu chưa có; không ghi đè `.env` đang sử dụng.

```bash
cd BE
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Đặt `JWT_SECRET_KEY` và `GATEWAY_SHARED_SECRET` đủ ít nhất 32 ký tự trong `BE/.env`. Tạo mỗi khóa bằng `python3 -c 'import secrets; print(secrets.token_urlsafe(48))'`. Chép cùng giá trị tương ứng sang `Gateway/.env`.

```bash
DEBUG=false .venv/bin/python -m uvicorn application.main:app --host 127.0.0.1 --port 8001 --reload
```

Với DB mới chưa có ADMIN, chạy trong một terminal khác tại `BE`:

```bash
.venv/bin/python -m application.tao_quan_tri --username admin --full-name "Quản trị viên"
```

CLI yêu cầu nhập mật khẩu; không có mật khẩu mặc định được tạo tự động. Nếu DB đang có ADMIN thì dùng tài khoản cũ.

## Chạy Gateway

Terminal khác, từ thư mục gốc repo:

```bash
cd Gateway
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn gateway_app.khoi_dong:app --host 127.0.0.1 --port 8000 --reload
```

`Gateway/.env` đặt `BACKEND_URL=http://127.0.0.1:8001`, JWT và khóa nội bộ khớp BE. Postman gọi cổng **8000**. BE cổng 8001 chỉ nhận request có khóa nội bộ của Gateway.

```http
POST http://127.0.0.1:8000/auth/login
Content-Type: application/json
```

```json
{"username":"admin","password":"MAT_KHAU_BAN_DA_DAT"}
```

Lấy `access_token` trả về, chọn Authorization → Bearer Token trong Postman và dán token. [Làm tiếp theo luồng này](docs/LUONG_HE_THONG.md).

## Cập nhật DB 25 bảng cũ về 23 bảng

Dừng BE/Gateway rồi chạy từ gốc repo:

```bash
BE/.venv/bin/python BE/scripts/bo_file_va_bo_dem.py
BE/.venv/bin/python BE/scripts/bo_file_va_bo_dem.py --apply
```

Lệnh đầu chỉ kiểm tra; `--apply` sao lưu dữ liệu/file ra thư mục riêng trước DDL. Các bảng nghiệp vụ đổi sang AUTO_INCREMENT, giữ nguyên ID/mã cũ. Hợp đồng mới dùng UUID cho mã. Không còn upload/download file đính kèm, ký hợp đồng và phát hành hóa đơn được xác nhận bằng trạng thái. Nội dung hóa đơn, VAT và thu/hoàn giữ nguyên.

Nếu DB còn 29 bảng, chạy `rut_gon_csdl.py --apply` để về 25 trước; nếu còn 40 bảng thì chạy `rut_gon_29_bang.py --apply` trước nữa. Các bước này đều có backup. MySQL DDL tự commit, hãy giữ backup được in ra.

[Phần trọng tâm: thanh toán và hóa đơn](docs/THANH_TOAN_VA_HOA_DON.md).

## Kiểm thử

Từ gốc repo:

```bash
BE/.venv/bin/python -m pytest BE/tests/test_procedure_contract.py Gateway/tests -q
```

Đặt `CMS_TEST_DATABASE_URL` trỏ tới **MySQL thử nghiệm riêng** có quyền CREATE/DROP DATABASE, rồi chạy:

```bash
BE/.venv/bin/python BE/tests/check_workflow.py
BE/.venv/bin/python BE/tests/check_simple_schema.py
BE/.venv/bin/python BE/tests/check_remove_files.py
```

Runner tạo và xóa database ngẫu nhiên của riêng nó. `check_workflow.py` kiểm tra quyền SALE, HS/thông tin sản phẩm, đặt mua, đủ tiền toàn bộ đơn, một chuyến, đóng kiện, kho CN/VN và chứng từ. `check_simple_schema.py` kiểm tra không mất/đếm trùng tiền và chạy lặp. Collection Postman tại `Gateway/postman/` dành cho thử thủ công; nhập đúng tài khoản và không dùng DB thật khi muốn tạo dữ liệu thử.
