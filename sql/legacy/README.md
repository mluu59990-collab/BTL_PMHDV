# SQL phiên bản cũ

Các file ở đây là bản lưu để tham khảo và kiểm thử migration, không phải bộ cài hiện tại. Không nạp chúng vào DB 25 bảng.

- `*_40.sql`: schema và thủ tục trước khi rút gọn; `check_migration.py` dùng DDL 40 bảng làm dữ liệu đầu vào thử nghiệm.
- `*_ho_so.sql`, `*_upgrade.sql`, `*_rename.sql`, `*_cleanup.sql`: các phiên bản trước khi tách nghiệp vụ thành bảng riêng.

Bộ cài hiện tại nằm ngay trong `sql/` và được mount theo thứ tự ở `BE/docker-compose.yml`. DB cũ 40 bảng dùng `BE/scripts/rut_gon_29_bang.py`, rồi schema 29 bảng dùng `BE/scripts/rut_gon_csdl.py` để về 25 bảng; cả hai đều kiểm tra và backup trước DDL.
