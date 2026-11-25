# Hệ thống mô phỏng đặt mua và vận chuyển — 23 bảng

Đây là một Backend FastAPI và một Gateway, dùng MySQL trên Docker. Người dùng là nhân viên: ADMIN, MANAGER hoặc SALE. Khách hàng chỉ là hồ sơ do SALE quản lý, không đăng ký tài khoản.

## Luồng chính

```mermaid
flowchart TD
 A[Đăng nhập nhân viên] --> B[SALE tạo khách hàng]
 B --> C[Tạo sản phẩm một bảng, có mã HS]
 C --> D[Tạo đơn mua và các mặt hàng]
 D --> E[Báo giá tiền hàng + phí mua hộ + phí vận chuyển]
 E --> F[Khách đồng ý: SUBMITTED]
 F --> G[Đã mua: PURCHASED, nhập tracking shop]
 G --> H[Tạo một đơn vận chuyển]
 H --> I[Xác nhận đơn, đóng kiện]
 I --> J[Kho Trung Quốc → vận chuyển → kho Việt Nam → giao khách]
 F --> K[Quản lý ghi nhận thu tiền hoặc hoàn tiền]
 K --> L[Kiểm tra đủ tổng tiền]
 J --> L
 L --> M[Hoàn tất đơn mua]
 B --> N[Thông tin xuất hóa đơn]
 N --> O[Hợp đồng: nháp → ký → gửi → khách trả → lưu trữ]
 C --> P[Tờ khai: sản phẩm, mã HS, thuế]
 O --> Q[Hóa đơn gắn hợp đồng và tờ khai]
 P --> Q
 Q --> R[Nháp → chính thức → gửi khách → hoàn tất]
```

Hợp đồng, tờ khai và hóa đơn là nhánh chứng từ mô phỏng. Hệ thống lưu thông tin chứng từ, không lưu file đính kèm và không kết nối Hải quan hoặc phát hành hóa đơn điện tử thật.

Kho chỉ có hai dòng CN và VN, được tạo sẵn. Không có API thêm, sửa hoặc xóa kho. Sản phẩm không phụ thuộc bảng danh mục quốc gia/đơn vị/nhóm/đóng gói.

## Quyền

| Vai trò | Quyền chính |
|---|---|
| SALE | Tạo khách, sản phẩm, báo giá, đơn mua, tracking và đơn vận chuyển; xem thu/hoàn của khách mình; chuẩn bị chứng từ của khách mình |
| MANAGER, ADMIN | Quản lý dữ liệu toàn hệ thống, tạo tài khoản nhân viên, điều phối kho/kiện, ghi thu/hoàn, ký hợp đồng và xác nhận hóa đơn |

SALE chỉ thao tác dữ liệu liên quan đến khách do mình phụ trách. Người dùng được sửa hồ sơ và mật khẩu của chính mình; khách hàng không có tài khoản đăng nhập. API quản trị quyền chỉ dành ADMIN/MANAGER.

## Code xử lý một request

```mermaid
sequenceDiagram
 actor U as Postman
 participant G as Gateway :8000
 participant R as Route + middleware BE :8001
 participant C as Use case
 participant S as DB adapter
 participant D as MySQL procedure
 U->>G: URL + Bearer access token + JSON
 G->>G: Kiểm tra JWT, lọc header giả mạo
 G->>R: Request + khóa nội bộ
 R->>R: Kiểm tra tài khoản/quyền và model dữ liệu
 R->>C: Dữ liệu đã kiểm tra
 C->>C: Phạm vi khách hàng, trạng thái, tính tiền
 C->>S: Gọi port lưu trữ
 S->>D: CALL procedure(...)
 D-->>C: Kết quả từ các bảng riêng
 C->>S: Commit hoặc rollback
 C-->>U: JSON hoặc lỗi rõ ràng
```

- `Gateway/gateway_app/dieu_phoi.py`: cổng vào và chuyển request.
- `BE/application/infrastructure/http/routes/`: khai báo GET, POST, PUT, PATCH, DELETE.
- `BE/application/domain/models/`: kiểm tra body, mã HS, số lượng, số tiền và trạng thái hợp lệ.
- `BE/application/application/use_cases/`: logic nghiệp vụ theo tài khoản, khách, sản phẩm, mua hàng, vận chuyển, tiền, chứng từ.
- `BE/application/domain/policies/`: các bước chuyển trạng thái cho phép.
- `BE/application/domain/ports/`: giao diện lưu trữ, token, mật khẩu.
- `BE/application/infrastructure/db/`: kết nối và gọi thủ tục. Ứng dụng không chạy SELECT/INSERT/UPDATE trực tiếp.
- `BE/application/infrastructure/security/`: băm mật khẩu và JWT.
- `BE/application/di/`: ghép các thành phần để ứng dụng chạy.
- `sql/`: định nghĩa bảng, view và stored procedure. Kết nối DB không thay thế bước cài các script này.
- `BE/scripts/`: công cụ quản trị chuyển phiên bản DB, được phép chạy DDL ngoài luồng API.
- `BE/tests/`, `Gateway/tests/`: kiểm thử luồng, migration, thủ tục và Gateway.
- `docs/`: schema, quy trình, danh sách API và body mẫu.

## Đăng nhập và đăng ký

ADMIN đầu tiên được tạo bằng CLI. Sau đó ADMIN/MANAGER gọi `POST /auth/register` để tạo nhân viên SALE hoặc quản lý. Body được kiểm tra tại model, use case băm mật khẩu rồi gọi `sp_register_user` ghi `nguoi_dung`.

`POST /auth/login` kiểm tra tài khoản đang ACTIVE và mật khẩu đã băm. BE trả access token JWT (mặc định 30 phút) và refresh token (7 ngày), lưu định danh refresh trong `ma_lam_moi`. Khi access token hết hạn, client phải gọi `POST /auth/refresh`; BE không tự gửi token mới khi client không yêu cầu. Refresh cũ được thu hồi khi xoay phiên. Logout thu hồi refresh; access token còn hiệu lực đến khi hết hạn.

File xử lý riêng: `accounts/dang_ky.py`, `dang_nhap.py`, `lam_moi_phien.py`, `dang_xuat.py` trong `application/use_cases/`; phần route và model cũng tách file riêng.

## Trạng thái đơn mua

```mermaid
stateDiagram-v2
 [*] --> DRAFT
 DRAFT --> QUOTED: Lưu báo giá
 QUOTED --> SUBMITTED: Khách xác nhận
 SUBMITTED --> PURCHASED: Đã mua
 PURCHASED --> COMPLETED: Đủ tiền, giao hàng, tracking và lịch sử CN/VN
 DRAFT --> CANCELLED
 QUOTED --> CANCELLED
 SUBMITTED --> CANCELLED
```

Mỗi đơn mua liên kết tối đa một đơn vận chuyển. Tạo lại qua API đơn mua trả chuyến đang liên kết, không nhân đôi. Mặt hàng được phân bổ vào kiện và kiểm tra không đóng vượt số lượng đơn.

## Tiền toàn bộ đơn

Tổng phải thu = tiền hàng quy đổi VND + phí mua hộ + phí vận chuyển. Khi đã có đơn vận chuyển, lấy phí vận chuyển thực tế trên đơn đó. Sổ `thanh_toan` lưu từng lần thu hoặc hoàn; một dòng thuộc đơn mua hoặc một đơn vận chuyển độc lập.

Ví dụ 500 áo × 10 CNY × 3.500 = 17.500.000 VND, mua hộ 20.000, vận chuyển 80.000: tổng 17.600.000. Thu 17.520.000 thì còn thiếu 80.000. Thu đủ mới được hoàn tất đơn mua. Hoàn tiền làm tăng số còn thiếu; tiền thừa phải được hoàn trước khi hoàn tất. Đơn hủy có tổng phải thu bằng 0 và hiển thị số phải hoàn nếu đã thu.

POST thu/hoàn được ghi nhận ngay. Không có bước duyệt giao dịch, phân bổ nhiều đơn, hạn mức nợ hay đối soát. `reference_code` chống ghi trùng: cùng mã và cùng nội dung trả kết quả cũ; khác nội dung trả 409.

[Schema 23 bảng](SCHEMA_CSDL.md) · [Toàn bộ API, body và file xử lý](TOAN_BO_CHUC_NANG_VA_LUONG_CODE.md) · [Hướng dẫn thu/hoàn](THANH_TOAN_CONG_NO.md).

ID hồ sơ được cấp bằng AUTO_INCREMENT riêng từng bảng. Mã hợp đồng mới có dạng `HD-<năm>-<UUID>`. Không dùng bảng bộ đếm. Chuyển trạng thái hợp đồng/hóa đơn không yêu cầu file đính kèm; phát hành hóa đơn vẫn cần số và ngày phát hành.
