# Gateway

Cổng 8000 nhận request từ Postman, kiểm tra JWT, loại header giả mạo rồi chuyển tới BE cổng 8001 với khóa nội bộ. BE kiểm tra lại tài khoản và quyền trong MySQL.

Tại thư mục Gateway, cấu hình `.env` theo `.env.example`: `BACKEND_URL=http://127.0.0.1:8001`, `JWT_SECRET_KEY` và `GATEWAY_SHARED_SECRET` khớp Backend.

```bash
.venv/bin/python -m uvicorn gateway_app.khoi_dong:app --host 127.0.0.1 --port 8000 --reload
```

[Hướng dẫn chạy đầy đủ](../README.md) · [Bộ Postman hiện tại](postman/README.md) · [90 API và body](../docs/TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md).

502 nghĩa là không kết nối được BE; 504 là timeout. Nếu mọi request vào BE đều 403 thì kiểm tra khóa nội bộ. Kiểm thử Gateway tại `Gateway/tests`; luồng Gateway + BE + MySQL được kiểm thử tại `BE/tests/check_workflow.py`.
