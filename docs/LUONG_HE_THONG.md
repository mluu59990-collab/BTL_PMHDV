# Hướng dẫn chạy và kiểm thử Logistics theo use case

Repo hiện có **10 bảng và 41 endpoint HTTP**. Mỗi use case bên dưới chứa luôn vai trò, thứ tự thao tác, URL, body mẫu và kết quả mong đợi. URL đi qua Gateway ở cổng 8000, không có tiền tố /api/v1.

## Danh sách use case

1. [UC01 — Khởi tạo và kiểm tra hệ thống](#uc01)
2. [UC02 — Đăng ký, đăng nhập và quản lý phiên](#uc02)
3. [UC03 — Xem, sửa hồ sơ và đổi mật khẩu](#uc03)
4. [UC04 — Quản trị tài khoản và phân quyền](#uc04)
5. [UC05 — Quản lý khách hàng và phân công SALE](#uc05)
6. [UC06 — Tạo, sửa và xác nhận đơn vận chuyển](#uc06)
7. [UC07 — Quản lý kho CN/VN](#uc07)
8. [UC08 — Đóng kiện, nhập/xuất kho, giao hàng và xem lịch sử](#uc08)
9. [UC09 — Ghi thu, hoàn phí và theo dõi công nợ đơn](#uc09)
10. [UC10 — Xem báo cáo vận hành](#uc10)

## Chuẩn bị trước khi demo

1. Chuẩn bị MySQL `cms_logistics`. MySQL cài ở máy thường dùng `3306`. Có thể chạy `docker compose -f BE/docker-compose.yml up -d` để dùng MySQL dev qua cổng host `3307`. Compose chỉ tự chạy SQL khi volume mới.
2. Nếu dùng MySQL local DB rỗng, tạo database `cms_logistics`, chọn nó và chạy theo thứ tự các file `sql/cms_logistics_schema.sql`, `cms_logistics_procedures.sql`, `cms_logistics_customers.sql`, `cms_logistics_orders.sql`, `cms_logistics_fulfillment.sql`, `cms_logistics_payments.sql`, `cms_logistics_reports.sql`. Database đã tồn tại cần nạp lại file procedure nếu đang dùng phiên bản cũ.
3. Chuẩn bị môi trường Python và `.env` riêng theo [README](../README.md). `BE/.env` có `DATABASE_URL`. Gateway mặc định chuyển tiếp đến `http://127.0.0.1:8001`. Hai service dùng chung giá trị `JWT_SECRET_KEY` và cùng giá trị `GATEWAY_SHARED_SECRET` tương ứng.
4. Nếu database chưa có ADMIN, chạy lệnh sau từ gốc repo và nhập mật khẩu theo nhắc của terminal.

```bash
(cd BE && .venv/bin/python -m app.bootstrap_admin --username admin --full-name "Quản trị viên")
```

5. Từ gốc repo, chạy hai lệnh sau ở hai terminal riêng.

```bash
cd BE && DEBUG=false .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

```bash
cd Gateway && .venv/bin/python -m uvicorn gateway_app.main:app --host 127.0.0.1 --port 8000 --reload
```

Trong Postman, mỗi bước bên dưới là một request. Chọn đúng method và sao chép URL. Với request có body, chọn **Body → raw → JSON**. Request GET/DELETE chọn **Body → none**. Với request cần đăng nhập, chọn **Authorization → Bearer Token**. Thay ID 1 bằng ID thật, giữ riêng ID tài khoản, khách, đơn, dòng hàng, kho, kiện và giao dịch.

### Sơ đồ use case theo vai trò

```mermaid
flowchart LR
    V["Khách chưa đăng nhập"]
    A["ADMIN"]
    S["SALE"]
    W["WAREHOUSE"]
    K["ACCOUNTANT"]
    C["CUSTOMER"]
    subgraph SYS["Hệ thống Logistics"]
        U1(["Đăng ký và đăng nhập"])
        U2(["Xem, sửa hồ sơ và đổi mật khẩu"])
        U3(["Quản lý quyền tài khoản và cấu hình kho"])
        U4(["Quản lý khách hàng và đơn"])
        U5(["Đóng kiện, nhập/xuất kho và giao hàng"])
        U6(["Ghi thu và hoàn phí"])
        U7(["Theo dõi dữ liệu trong phạm vi được cấp"])
        U8(["Báo cáo vận hành theo vai trò"])
    end
    V --- U1
    A --- U3 & U4 & U5 & U6 & U8
    S --- U4 & U7
    W --- U5 & U7 & U8
    K --- U6 & U7 & U8
    C --- U7
    A & S & W & K & C --- U2
```

Chuỗi demo chính là UC01 → UC02 → UC05 → UC06 → UC07 → UC08 → UC09 → UC10. UC03 và UC04 có thể thử riêng bằng tài khoản mẫu sau khi lấy token.

```mermaid
flowchart TD
    A["ADMIN tạo kho và gán SALE cho khách"] --> B["ADMIN hoặc SALE tạo đơn và các dòng hàng"]
    B --> C["Xác nhận đơn"]
    C --> D["ADMIN hoặc WAREHOUSE đóng kiện từ các dòng hàng"]
    D --> E["Nhập kho"]
    E --> F["Xuất kho"]
    F -->|"Còn điểm trung chuyển"| E
    F -->|"Giao cho khách"| G["Đánh dấu kiện đã giao"]
    G --> H{"Đã giao đủ mọi dòng hàng?"}
    H -->|"Có"| I["Đơn DELIVERED"]
    H -->|"Chưa"| J["Đơn vẫn SHIPPING"]
    C --> K["ADMIN hoặc ACCOUNTANT ghi thu phí"]
    K --> L["Ghi hoàn theo số dư nếu phát sinh"]
    I --> M["Xem lịch sử và báo cáo"]
    L --> M
```

<a id="uc01"></a>
## UC01 — Khởi tạo và kiểm tra hệ thống

**Mã nguồn** [main.py](../BE/app/main.py) và [bootstrap_admin.py](../BE/app/bootstrap_admin.py).

Người cài đặt. Thực hiện phần chuẩn bị ngay phía trên rồi kiểm tra hai tầng theo thứ tự.

### Bước 1 — Kiểm tra Gateway

`GET http://127.0.0.1:8000/gateway/health`

Mong đợi trạng thái ok của Gateway.

**Thành công** HTTP 200. **Quyền** Công khai.

**Body** Không có.

### Bước 2 — Kiểm tra Backend và MySQL

`GET http://127.0.0.1:8000/health`

Mong đợi Backend và MySQL đều ok. Nếu bước trước chạy được nhưng bước này lỗi, kiểm tra Backend và kết nối MySQL.

**Thành công** HTTP 200. **Quyền** Công khai.

**Body** Không có.

<a id="uc02"></a>
## UC02 — Đăng ký, đăng nhập và quản lý phiên

**Mã nguồn** [sessions.py](../BE/app/application/use_cases/sessions.py).

Người chưa đăng nhập hoặc người giữ refresh token. Trong Postman chọn **No Auth** cho các request ở mục này.

```mermaid
sequenceDiagram
    actor C as Client
    participant G as Gateway 8000
    participant B as Backend 8001
    participant D as MySQL
    C->>G: POST /auth/login (username, password)
    G->>B: Chuyển request kèm X-Gateway-Key
    B->>D: sp_get_user_for_login
    B->>B: Kiểm Argon2id và tạo token
    B->>D: sp_create_session + COMMIT
    B-->>G: access_token, refresh_token, expires_in
    G-->>C: 200 và token
    C->>G: GET /orders + Bearer access_token
    G->>G: Kiểm chữ ký, loại token, hạn sử dụng
    G->>B: Chuyển request với khóa nội bộ
    B->>D: sp_get_auth_user + sp_list_orders
    D-->>B: Đơn trong phạm vi được xem
    B-->>G: 200 và dữ liệu
    G-->>C: 200 và dữ liệu
```

### Bước 1 — Đăng ký CUSTOMER

`POST http://127.0.0.1:8000/auth/register`

Tạo một tài khoản thử CUSTOMER. Lưu tên đăng nhập và mật khẩu nếu muốn kiểm thử quyền CUSTOMER. Nếu đã có tài khoản thì có thể bỏ qua.

**Thành công** HTTP 201. **Quyền** Công khai.

```json
{"username":"customer_demo","password":"demo-pass-123","full_name":"Khách Demo","email":"customer@example.com","phone":"0901234567"}
```

### Bước 2 — Lấy cặp token

`POST http://127.0.0.1:8000/auth/login`

Dùng ADMIN đã tạo hoặc tài khoản thử. Sao chép giá trị access_token vào Authorization → Bearer Token, không gõ lại chữ Bearer. Giữ refresh_token để làm bước sau.

**Thành công** HTTP 200. **Quyền** Công khai.

```json
{"username":"admin","password":"MAT_KHAU_DA_DAT"}
```

### Bước 3 — Xoay refresh token

`POST http://127.0.0.1:8000/auth/refresh`

Gửi refresh token hiện tại khi cần gia hạn. Lưu cả hai token mới. Hệ thống đã thu hồi refresh token cũ.

**Thành công** HTTP 200. **Quyền** Refresh token.

```json
{"refresh_token":"REFRESH_TOKEN_HIEN_TAI"}
```

### Bước 4 — Thu hồi phiên

`POST http://127.0.0.1:8000/auth/logout`

Để bước này làm cuối buổi demo hoặc dùng phiên riêng. Gửi refresh token mới nhất, mong đợi HTTP 204. Khi thử refresh lại bằng token đã logout, mong đợi 401.

**Thành công** HTTP 204. **Quyền** Refresh token.

```json
{"refresh_token":"REFRESH_TOKEN_HIEN_TAI"}
```

<a id="uc03"></a>
## UC03 — Xem, sửa hồ sơ và đổi mật khẩu

**Mã nguồn** [profile.py](../BE/app/application/use_cases/profile.py).

Mọi tài khoản đang hoạt động dùng access token của chính mình.

### Bước 1 — Xem hồ sơ gồm email và số điện thoại

`GET http://127.0.0.1:8000/auth/me`

Xác nhận token đang trỏ đến đúng tài khoản.

**Thành công** HTTP 200. **Quyền** Đã đăng nhập.

**Body** Không có.

### Bước 2 — Sửa hồ sơ

`PATCH http://127.0.0.1:8000/auth/me`

Thử sửa tên hoặc liên hệ. Có thể gửi null cho email/phone để xóa. Gọi lại GET hồ sơ để kiểm tra.

**Thành công** HTTP 200. **Quyền** Đã đăng nhập.

```json
{"full_name":"Nguyễn Văn An","email":"an@example.com","phone":"0901234567"}
```

### Bước 3 — Đổi mật khẩu

`POST http://127.0.0.1:8000/auth/change-password`

Dùng tài khoản thử. HTTP 204 nghĩa là đổi thành công. Đăng nhập lại bằng mật khẩu mới để lấy cặp token mới.

**Thành công** HTTP 204. **Quyền** Đã đăng nhập.

```json
{"current_password":"MAT_KHAU_HIEN_TAI","new_password":"MAT_KHAU_MOI"}
```

### Bước 4 — Xem vai trò và danh sách quyền

`GET http://127.0.0.1:8000/auth/permissions`

Xem vai trò và các quyền hệ thống trả về cho tài khoản đang đăng nhập.

**Thành công** HTTP 200. **Quyền** Đã đăng nhập.

**Body** Không có.

<a id="uc04"></a>
## UC04 — Quản trị tài khoản và phân quyền

**Mã nguồn** [user_admin.py](../BE/app/application/use_cases/user_admin.py).

ADMIN. Nên tạo một tài khoản thử ở UC02 để kiểm tra đổi quyền.

### Bước 1 — Danh sách tài khoản

`GET http://127.0.0.1:8000/users?limit=10&offset=0`

Tìm ID theo username. Chọn tài khoản thử, tránh sửa quyền của ADMIN đang thao tác.

**Thành công** HTTP 200. **Quyền** ADMIN.

**Body** Không có.

### Bước 2 — Đổi vai trò hoặc trạng thái

`PATCH http://127.0.0.1:8000/users/1/access`

Thay 1 bằng ID tìm được. Ví dụ đổi CUSTOMER thử thành SALE; đăng nhập lại với tài khoản đó để kiểm tra quyền.

**Thành công** HTTP 200. **Quyền** ADMIN.

```json
{"role":"SALE","status":"ACTIVE"}
```

<a id="uc05"></a>
## UC05 — Quản lý khách hàng và phân công SALE

**Mã nguồn** [customers.py](../BE/app/application/use_cases/customers.py).

ADMIN quản lý mọi hồ sơ. SALE quản lý hồ sơ được giao và mặc định phụ trách hồ sơ mình tạo. CUSTOMER chỉ đọc hồ sơ liên kết với mình.

### Bước 1 — Tạo hồ sơ

`POST http://127.0.0.1:8000/customers`

Tạo một hồ sơ đang hoạt động và lưu id làm customer_id.

**Thành công** HTTP 201. **Quyền** ADMIN, SALE.

```json
{"name":"Khách Demo","phone":"0901234567","email":"customer@example.com","address":"Hà Nội"}
```

### Bước 2 — Xem danh sách khách hàng

`GET http://127.0.0.1:8000/customers?limit=20&offset=0`

Xem khách xuất hiện trong danh sách. Có thể lọc bằng `search` và `active_only`.

**Thành công** HTTP 200. **Quyền** Quyền đọc khách.

**Body** Không có.

### Bước 3 — Chi tiết khách

`GET http://127.0.0.1:8000/customers/1`

Thay 1 bằng customer_id và kiểm tra thông tin.

**Thành công** HTTP 200. **Quyền** Quyền đọc khách.

**Body** Không có.

### Bước 4 — Sửa hồ sơ theo phạm vi

`PATCH http://127.0.0.1:8000/customers/1`

Cập nhật hồ sơ vừa tạo. ADMIN có thể gửi sale_id để phân công và user_id để liên kết tài khoản CUSTOMER. Các ID này lấy từ UC04.

**Thành công** HTTP 200. **Quyền** ADMIN, SALE.

```json
{"address":"Đà Nẵng"}
```

### Bước 5 — Ngừng hoạt động hồ sơ theo phạm vi

`DELETE http://127.0.0.1:8000/customers/1`

Đây là ngừng hoạt động, không xóa dữ liệu. Dùng hồ sơ thử riêng hoặc để sau khi đã tạo xong đơn demo.

**Thành công** HTTP 204. **Quyền** ADMIN, SALE.

**Body** Không có.

<a id="uc06"></a>
## UC06 — Tạo, sửa và xác nhận đơn vận chuyển

**Mã nguồn** [orders.py](../BE/app/application/use_cases/orders.py).

ADMIN hoặc SALE phụ trách khách ghi dữ liệu. WAREHOUSE và ACCOUNTANT đọc tất cả đơn. CUSTOMER chỉ xem đơn thuộc hồ sơ mình.

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> CONFIRMED
    PENDING --> CANCELLED: đủ điều kiện hủy
    CONFIRMED --> CANCELLED: đủ điều kiện hủy
    CONFIRMED --> SHIPPING: có kiện xuất kho
    SHIPPING --> DELIVERED: giao đủ mọi dòng hàng
    CANCELLED --> [*]
    DELIVERED --> [*]
```

Khi đơn đã có kiện, trạng thái SHIPPING và DELIVERED phải khớp với tiến độ giao. Hủy trước vận chuyển cần toàn bộ kiện đã hủy và số thu ròng bằng 0.

### Bước 1 — Tạo đơn và dòng hàng

`POST http://127.0.0.1:8000/orders`

Dùng customer_id từ UC05. Lưu id trả về làm order_id.

**Thành công** HTTP 201. **Quyền** ADMIN, SALE.

```json
{"customer_id":1,"recipient_name":"Nguyễn Văn An","recipient_phone":"0901234567","recipient_address":"Đà Nẵng","shipping_fee":"150000.00","items":[{"name":"Áo thun","quantity":10}]}
```

### Bước 2 — Xem danh sách đơn

`GET http://127.0.0.1:8000/orders?limit=20&offset=0`

Kiểm tra đơn mới trong danh sách. Có thể lọc bằng `customer_id`, `status` hoặc `search`. Thử thêm `&status=PENDING` vào cuối URL.

**Thành công** HTTP 200. **Quyền** Quyền đọc đơn.

**Body** Không có.

### Bước 3 — Chi tiết đơn và dòng hàng

`GET http://127.0.0.1:8000/orders/1`

Thay 1 bằng order_id. Lưu items[].id của dòng hàng cần đóng kiện.

**Thành công** HTTP 200. **Quyền** Quyền đọc đơn.

**Body** Không có.

### Bước 4 — Sửa thông tin đơn

`PATCH http://127.0.0.1:8000/orders/1`

Sửa khi đơn còn PENDING, trước khi có kiện hoặc giao dịch.

**Thành công** HTTP 200. **Quyền** ADMIN, SALE.

```json
{"recipient_address":"123 Nguyễn Trãi, Đà Nẵng","note":"Gọi trước khi giao"}
```

### Bước 5 — Chuyển trạng thái đơn

`PATCH http://127.0.0.1:8000/orders/1/status`

Xác nhận để chuyển sang UC08 hoặc UC09. Nếu cần test CANCELLED, dùng đơn đứng riêng, chưa vận chuyển và đủ điều kiện hủy.

**Thành công** HTTP 200. **Quyền** ADMIN, SALE.

```json
{"status":"CONFIRMED"}
```

<a id="uc07"></a>
## UC07 — Quản lý kho CN/VN

**Mã nguồn** [warehouses.py](../BE/app/application/use_cases/warehouses.py).

ADMIN tạo, sửa và ngừng hoạt động kho. WAREHOUSE đọc được toàn bộ kho. SALE/CUSTOMER chỉ xem các kho mà kiện trong phạm vi của họ đã đi qua.

### Bước 1 — Tạo kho

`POST http://127.0.0.1:8000/warehouses`

Tạo kho và lưu id làm warehouse_id. Có thể tạo thêm kho CN với mã kho khác nếu muốn demo trung chuyển.

**Thành công** HTTP 201. **Quyền** ADMIN.

```json
{"warehouse_code":"VN_DEMO_01","name":"Kho Đà Nẵng","address":"Đà Nẵng","country_code":"VN"}
```

### Bước 2 — Xem danh sách kho

`GET http://127.0.0.1:8000/warehouses?limit=20&offset=0`

Kiểm tra danh sách kho đang hoạt động. Có thể lọc bằng `active_only` và `search`.

**Thành công** HTTP 200. **Quyền** Quyền đọc kho.

**Body** Không có.

### Bước 3 — Chi tiết kho

`GET http://127.0.0.1:8000/warehouses/1`

Thay 1 bằng warehouse_id.

**Thành công** HTTP 200. **Quyền** Quyền đọc kho.

**Body** Không có.

### Bước 4 — Sửa kho

`PATCH http://127.0.0.1:8000/warehouses/1`

Sửa thông tin kho vừa tạo.

**Thành công** HTTP 200. **Quyền** ADMIN.

```json
{"name":"Kho Đà Nẵng cập nhật","is_active":true}
```

### Bước 5 — Ngừng hoạt động kho

`DELETE http://127.0.0.1:8000/warehouses/1`

Dùng một kho trống riêng hoặc để sau khi demo hoàn tất. Kho còn kiện chưa thể ngừng hoạt động.

**Thành công** HTTP 204. **Quyền** ADMIN.

**Body** Không có.

<a id="uc08"></a>
## UC08 — Đóng kiện, nhập/xuất kho, giao hàng và xem lịch sử

**Mã nguồn** [packages.py](../BE/app/application/use_cases/packages.py).

ADMIN hoặc WAREHOUSE thao tác. Chuẩn bị đơn CONFIRMED, dòng hàng và kho đang hoạt động từ UC06–07.

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> IN_WAREHOUSE: nhập kho
    IN_WAREHOUSE --> IN_TRANSIT: xuất kho
    IN_TRANSIT --> IN_WAREHOUSE: nhập kho kế tiếp
    IN_TRANSIT --> DELIVERED: giao thành công
    CREATED --> CANCELLED
    IN_WAREHOUSE --> CANCELLED
    DELIVERED --> [*]
    CANCELLED --> [*]
```

Kiện phân bổ từ dòng hàng có trong đơn. Khi xuất kiện đầu tiên, đơn tự chuyển SHIPPING. Khi giao đủ mọi dòng hàng, đơn tự chuyển DELIVERED.

### Bước 1 — Đóng kiện

`POST http://127.0.0.1:8000/packages`

Thay order_id và order_item_id. Lưu id kết quả làm package_id.

**Thành công** HTTP 201. **Quyền** ADMIN, WAREHOUSE.

```json
{"order_id":1,"weight_kg":"3.500","length_cm":"40.00","width_cm":"30.00","height_cm":"20.00","items":[{"order_item_id":1,"quantity":10}]}
```

### Bước 2 — Xem danh sách kiện

`GET http://127.0.0.1:8000/packages?order_id=1&limit=20&offset=0`

Lọc theo `order_id` của đơn vừa đóng. Có thể dùng thêm `warehouse_id`, `status` và `search`.

**Thành công** HTTP 200. **Quyền** Quyền đọc kiện.

**Body** Không có.

### Bước 3 — Chi tiết kiện và hàng trong kiện

`GET http://127.0.0.1:8000/packages/1`

Thay 1 bằng package_id để kiểm tra hàng trong kiện.

**Thành công** HTTP 200. **Quyền** Quyền đọc kiện.

**Body** Không có.

### Bước 4 — Sửa kiện trước nhập kho

`PATCH http://127.0.0.1:8000/packages/1`

Thử sửa trọng lượng trước lần nhập kho đầu tiên.

**Thành công** HTTP 200. **Quyền** ADMIN, WAREHOUSE.

```json
{"weight_kg":"3.750"}
```

### Bước 5 — Nhập/xuất, giao hoặc hủy

`PATCH http://127.0.0.1:8000/packages/1/status`

Gửi từng body riêng. Nhập kho → xuất kho → giao. Nếu trung chuyển, lặp nhập kho và xuất kho với kho tiếp theo trước khi giao. Body hủy dùng cho kiện khác đang CREATED hoặc IN_WAREHOUSE.

**Thành công** HTTP 200. **Quyền** ADMIN, WAREHOUSE.

Nhập kho

```json
{"status":"IN_WAREHOUSE","warehouse_id":1}
```

Xuất kho

```json
{"status":"IN_TRANSIT"}
```

Đã giao

```json
{"status":"DELIVERED"}
```

Hủy kiện thử

```json
{"status":"CANCELLED"}
```

### Bước 6 — Lịch sử vận chuyển

`GET http://127.0.0.1:8000/packages/1/history?limit=50&offset=0`

Xác nhận các mốc xuất hiện đúng thứ tự. Kiểm tra lại đơn bằng bước xem chi tiết ở UC06. Khi đã giao đủ mọi dòng hàng, đơn chuyển DELIVERED.

**Thành công** HTTP 200. **Quyền** Quyền đọc kiện.

**Body** Không có.

<a id="uc09"></a>
## UC09 — Ghi thu, hoàn phí và theo dõi công nợ đơn

**Mã nguồn** [payments.py](../BE/app/application/use_cases/payments.py).

ADMIN hoặc ACCOUNTANT ghi giao dịch. SALE và CUSTOMER chỉ đọc thanh toán thuộc các đơn trong phạm vi.

### Bước 1 — Thu, hoàn, thu ròng và số tiền phải thu/hoàn của đơn

`GET http://127.0.0.1:8000/orders/1/payment-summary`

Xem phí và số còn phải thu. Đổi 1 thành order_id và chọn đơn đã CONFIRMED, SHIPPING hoặc DELIVERED để ghi thu.

**Thành công** HTTP 200. **Quyền** Quyền đọc thanh toán.

**Body** Không có.

### Bước 2 — Ghi thu phí

`POST http://127.0.0.1:8000/payments`

Thu tối đa số còn phải thu. Lưu id trả về làm payment_id và dùng reference_code mới cho mỗi khoản thực tế.

**Thành công** HTTP 201 hoặc 200. **Quyền** ADMIN, ACCOUNTANT.

```json
{"order_id":1,"amount":"150000.00","method":"BANK_TRANSFER","reference_code":"THU_DEMO_001"}
```

### Bước 3 — Xem danh sách giao dịch

`GET http://127.0.0.1:8000/payments?order_id=1&limit=20&offset=0`

Lọc theo `order_id` vừa thu. Có thể lọc thêm bằng `transaction_type`, `method`, `date_from`, `date_to` và `search`.

**Thành công** HTTP 200. **Quyền** Quyền đọc thanh toán.

**Body** Không có.

### Bước 4 — Chi tiết theo ID giao dịch

`GET http://127.0.0.1:8000/payments/1`

Thay 1 bằng payment_id, không dùng order_id ở URL này.

**Thành công** HTTP 200. **Quyền** Quyền đọc thanh toán.

**Body** Không có.

### Bước 5 — Ghi hoàn phí

`POST http://127.0.0.1:8000/payments/refunds`

Dùng mã tham chiếu riêng và số hoàn không vượt số thu ròng. Gọi lại payment-summary để xem số tiền thay đổi.

**Thành công** HTTP 201 hoặc 200. **Quyền** ADMIN, ACCOUNTANT.

```json
{"order_id":1,"amount":"20000.00","method":"CASH","reference_code":"HOAN_DEMO_001"}
```

Nếu gửi lại cùng mã và nội dung, API trả HTTP 200 cùng giao dịch cũ. Mã đã dùng với nội dung khác trả 409. API ghi thu và hoàn vào sổ giao dịch.

<a id="uc10"></a>
## UC10 — Xem báo cáo vận hành

**Mã nguồn** [reports.py](../BE/app/application/use_cases/reports.py).

Dùng token có quyền tương ứng với từng báo cáo. Nên chạy sau khi đã có đơn, kiện và giao dịch mẫu.

### Bước 1 — Đếm đơn theo trạng thái, gồm trạng thái có 0 đơn

`GET http://127.0.0.1:8000/reports/orders`

ADMIN/WAREHOUSE/ACCOUNTANT xem tổng số đơn và số đơn theo từng trạng thái.

**Thành công** HTTP 200. **Quyền** ADMIN, WAREHOUSE, ACCOUNTANT.

**Body** Không có.

### Bước 2 — Số kiện và tổng cân nặng theo kho

`GET http://127.0.0.1:8000/reports/warehouses`

ADMIN/WAREHOUSE xem số kiện đang nằm trong kho và tổng khối lượng. Kho trống vẫn xuất hiện.

**Thành công** HTTP 200. **Quyền** ADMIN, WAREHOUSE.

**Body** Không có.

### Bước 3 — Tổng hợp thu/hoàn theo kỳ

`GET http://127.0.0.1:8000/reports/payments?date_from=2026-11-01T00:00:00%2B07:00&date_to=2026-12-01T00:00:00%2B07:00`

ADMIN/ACCOUNTANT chọn kỳ có giao dịch vừa tạo. Cả hai mốc cần múi giờ. Khoảng tính gồm date_from và không gồm date_to. Dấu + trong URL phải mã hóa thành %2B.

**Thành công** HTTP 200. **Quyền** ADMIN, ACCOUNTANT.

**Body** Không có.

## Cấu trúc repo và kiến trúc

| Đường dẫn | Vai trò |
|---|---|
| [`BE/app/main.py`](../BE/app/main.py) | Khởi tạo Backend, middleware kiểm tra khóa từ Gateway, health check và gắn các router. |
| [`BE/app/application/`](../BE/app/application/) | Use case Logistics và các hàm dùng chung để xử lý dữ liệu theo nghiệp vụ. |
| [`BE/app/domain/`](../BE/app/domain/) | Validation, lỗi, quy tắc phân quyền hồ sơ và hợp đồng với database/adapter xác thực. |
| [`BE/app/di/`](../BE/app/di/) | Tạo thành phần xác thực và đăng ký router tại một chỗ. |
| [`BE/app/infrastructure/`](../BE/app/infrastructure/) | Router HTTP, SQLAlchemy/asyncmy, Argon2id và JWT. |
| [`BE/app/bootstrap_admin.py`](../BE/app/bootstrap_admin.py) | CLI tạo ADMIN lúc cài đặt. |
| [`Gateway/gateway_app/`](../Gateway/gateway_app/) | Khởi tạo Gateway, cấu hình upstream, kiểm JWT, chuyển request/response với HTTPX. |
| [`sql/`](../sql/) | Một file schema và sáu file stored procedure: auth, khách, đơn, kho/kiện, thanh toán, báo cáo. |
| [`sql/legacy/`](../sql/legacy/) | SQL của schema trước đây, lưu để tham khảo lịch sử. |
| [`BE/docker-compose.yml`](../BE/docker-compose.yml) | MySQL 8.4 cho dev, cổng host 3307, gắn các file SQL khởi tạo. |
| [`BE/tests/`](../BE/tests/), [`Gateway/tests/`](../Gateway/tests/), [`Gateway/integration/`](../Gateway/integration/) | Kiểm thử nghiệp vụ với MySQL tạm, test Gateway và test luồng xác thực với DB giả lập. Báo cáo được kiểm trong runner thanh toán. |
| [`Gateway/postman/`](../Gateway/postman/) | Bốn collection gồm Gateway, Orders, Fulfillment và Payments. |
| `BTL/postman/` và `postman/` | Vị trí globals Postman ở Git và cấu hình Postman đang có ở workspace. API và collection nằm tại các thư mục nêu trên. |
| [`doc/`](../doc/) và [`docs/`](./) | Kế hoạch/SRS gốc trong `doc/`, tài liệu API hiện hành trong `docs/`. |
| [`pyproject.toml`](../pyproject.toml), `requirements*.txt`, `.env.example` và `.gitignore` | Cấu hình Ruff/Pytest, dependencies, mẫu biến môi trường và quy tắc Git bỏ qua file local. |

Phạm vi triển khai hiện tại là vận chuyển và ghi nhận phí. Repo chưa có frontend, tích hợp ngân hàng, danh mục sản phẩm bán hàng, mua hộ, tỷ giá, biểu phí hoặc hồ sơ hoàn thuế. `items` trong đơn là các dòng hàng khách gửi.

```mermaid
flowchart LR
    C["Postman hoặc ứng dụng gọi API"] -->|"HTTP :8000"| G["FastAPI Gateway"]
    G -->|"HTTP :8001 + X-Gateway-Key"| B["FastAPI Backend"]
    B -->|"SQLAlchemy + asyncmy · CALL procedure"| D[("MySQL cms_logistics · 10 bảng")]
    CLI["CLI khởi tạo ADMIN"] -->|"CALL sp_bootstrap_admin"| D
```

Gateway nhận HTTP tại `127.0.0.1:8000`. Gateway kiểm access JWT trên các route cần xác thực, loại bỏ header nhận dạng nội bộ do client gửi và chèn `X-Gateway-Key` của hệ thống khi chuyển tiếp đến Backend. Backend kiểm khóa, đọc trạng thái và vai trò tài khoản từ MySQL để xét quyền hiện tại. Route nghiệp vụ gọi stored procedure, commit dữ liệu khi thành công và rollback khi lỗi. Các thao tác như cập nhật kiện, ghi lịch sử và đồng bộ đơn nằm trong cùng transaction.

## Sơ đồ quan hệ 10 bảng

```mermaid
erDiagram
    nguoi_dung ||--o{ ma_lam_moi : "phiên làm mới"
    nguoi_dung o|--o| khach_hang : "tài khoản liên kết"
    nguoi_dung o|--o{ khach_hang : "SALE phụ trách"
    nguoi_dung ||--o{ don_hang : "tạo đơn"
    khach_hang ||--o{ don_hang : "đặt vận chuyển"
    don_hang ||--o{ chi_tiet_don_hang : "dòng hàng"
    don_hang ||--o{ kien_hang : "đóng kiện"
    chi_tiet_don_hang ||--o{ chi_tiet_kien_hang : "phân bổ hàng"
    kien_hang ||--o{ chi_tiet_kien_hang : "hàng trong kiện"
    kho_hang o|--o{ kien_hang : "kho hiện tại"
    kien_hang ||--o{ lich_su_van_chuyen : "mốc vận chuyển"
    kho_hang o|--o{ lich_su_van_chuyen : "kho tại mốc"
    nguoi_dung ||--o{ lich_su_van_chuyen : "ghi nhận mốc"
    don_hang ||--o{ thanh_toan : "giao dịch phí"
    nguoi_dung ||--o{ thanh_toan : "ghi thu hoàn"
```

| Bảng | Dữ liệu chính |
|---|---|
| `nguoi_dung` | Tài khoản, Argon2 hash, liên hệ, vai trò, trạng thái. |
| `ma_lam_moi` | ID phiên refresh, hạn sử dụng, thời gian thu hồi. |
| `khach_hang` | Hồ sơ người gửi, tài khoản CUSTOMER liên kết, SALE phụ trách. |
| `don_hang` | Mã đơn, người nhận, phí vận chuyển, trạng thái. |
| `chi_tiet_don_hang` | Tên hàng, số lượng, ghi chú từng dòng. |
| `kho_hang` | Mã kho, tên, địa chỉ, quốc gia CN/VN, trạng thái hoạt động. |
| `kien_hang` | Mã vận đơn, số đo, cân nặng, kho hiện tại, trạng thái kiện. |
| `chi_tiet_kien_hang` | Dòng hàng và số lượng được phân bổ vào kiện. |
| `lich_su_van_chuyen` | Trạng thái, kho, ghi chú, người thao tác và thời gian của từng mốc. |
| `thanh_toan` | Thu hoặc hoàn, số tiền, phương thức, mã tham chiếu và người ghi nhận. |

Nguồn schema: [`sql/cms_logistics_schema.sql`](../sql/cms_logistics_schema.sql).

## Kiểm thử tự động

Import collection trong [Gateway/postman](../Gateway/postman/) để thử bằng Postman. Bộ runner dưới đây tạo MySQL tạm và tự dọn dữ liệu.

```bash
BE/.venv/bin/python -m pip install -r BE/requirements-dev.txt
BE/.venv/bin/python -m pytest -q
BE/.venv/bin/python Gateway/integration/check_flow.py BE
BE/.venv/bin/python BE/tests/check_customers.py
BE/.venv/bin/python BE/tests/check_orders.py
BE/.venv/bin/python BE/tests/check_fulfillment.py
BE/.venv/bin/python BE/tests/check_payments.py
```

Có thể thêm `--postman` vào các runner đơn, kho/kiện và thanh toán khi Postman CLI đã cài. Runner thanh toán cũng xác minh ba API báo cáo.
