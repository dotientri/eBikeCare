# Mã Mermaid để nhập vào draw.io

## Cách nhập

1. Mở [draw.io](https://app.diagrams.net/) và tạo trang vẽ.
2. Chọn **Arrange → Insert → Mermaid** (một số phiên bản hiển thị **Insert → Advanced → Mermaid**).
3. Sao chép **một khối mã** bên dưới, bắt đầu từ `flowchart` và kết thúc ở dòng cuối cùng; không sao chép dấu ```mermaid.
4. Dán vào hộp Mermaid, xem trước rồi chọn **Insert**.
5. Để sửa trực tiếp từng khối, giữ sơ đồ Mermaid dưới dạng một đối tượng; nếu cần chỉnh từng hình khối trong draw.io, dùng chức năng chuyển/ungroup sau khi chèn nếu phiên bản đang dùng hỗ trợ.

Mỗi khối là một sơ đồ độc lập. Các sơ đồ mô tả hệ thống hiện tại; không biểu diễn nhắc thông báo nền, định tuyến trong ứng dụng hoặc tính khoảng cách vì các chức năng đó chưa được triển khai.

---

## Sơ đồ 1 — Kiến trúc triển khai EV Care

〔Dùng cho Hình 3.1 trong báo cáo〕

```mermaid
flowchart LR
    CUSTOMER["Khách hàng"]
    STAFF["Nhân viên / Quản lý cửa hàng"]
    ADMIN["Quản trị viên"]

    subgraph CLIENTS["Thiết bị người dùng"]
        ANDROID["Ứng dụng Flutter Android"]
        WEB["Ứng dụng Flutter Web"]
    end

    subgraph BACKEND["Máy chủ ứng dụng"]
        API["FastAPI REST API<br/>JSON · JWT"]
        AUTH["Xác thực và phân quyền"]
        VEHICLE["Hồ sơ xe<br/>Lịch sử bảo dưỡng"]
        REMINDER["Lịch nhắc theo ngày / km"]
        APPOINTMENT["Lịch hẹn và báo giá"]
        STORE["Cửa hàng và danh bạ trung tâm"]
        INVENTORY["Linh kiện và tồn kho"]
        PAYMENT["Hóa đơn và thanh toán"]
        WEBHOOK["Endpoint nhận webhook"]
    end

    DB[("PostgreSQL<br/>Users · Vehicles · Appointments<br/>Reminders · Stores · Inventory · Payments")]

    subgraph MAP_SERVICES["Dịch vụ bản đồ bên ngoài"]
        OSM["OpenStreetMap HOT<br/>Lớp bản đồ"]
        GOOGLE["Google Maps<br/>Mở tìm kiếm địa chỉ bên ngoài"]
    end

    subgraph TEST_SERVICES["Chỉ dùng khi kiểm thử tích hợp"]
        TUNNEL["HTTPS tunnel ngrok<br/>URL có thể thay đổi"]
        SEPAY["SePay Test mode<br/>Giao dịch mô phỏng"]
    end

    CUSTOMER --> ANDROID
    CUSTOMER --> WEB
    STAFF --> ANDROID
    STAFF --> WEB
    ADMIN --> WEB

    ANDROID -->|"REST / JSON / JWT"| API
    WEB -->|"REST / JSON / JWT"| API

    API --> AUTH
    API --> VEHICLE
    API --> REMINDER
    API --> APPOINTMENT
    API --> STORE
    API --> INVENTORY
    API --> PAYMENT

    AUTH --> DB
    VEHICLE --> DB
    REMINDER --> DB
    APPOINTMENT --> DB
    STORE --> DB
    INVENTORY --> DB
    PAYMENT --> DB
    WEBHOOK --> DB

    ANDROID -->|"Tải tile bản đồ"| OSM
    WEB -->|"Tải tile bản đồ"| OSM
    STORE -->|"Trả danh sách cửa hàng / tọa độ"| API
    ANDROID -->|"Mở liên kết tìm địa chỉ"| GOOGLE
    WEB -->|"Mở liên kết tìm địa chỉ"| GOOGLE

    SEPAY -.->|"Webhook giao dịch mô phỏng"| TUNNEL
    TUNNEL -.->|"Chuyển tiếp HTTPS đến API"| WEBHOOK
    API -.->|"Hiển thị mã QR / thông tin theo cấu hình"| ANDROID
    API -.->|"Hiển thị mã QR / thông tin theo cấu hình"| WEB

    NOTE["Giới hạn hiện tại:<br/>Chưa có thông báo nền tự động;<br/>chưa tính khoảng cách hoặc vẽ tuyến đường trong ứng dụng."]
    REMINDER -.-> NOTE
    OSM -.-> NOTE
```

---

## Sơ đồ 2 — Luồng tạo và xác định lịch nhắc bảo dưỡng

〔Dùng cho Hình 3.3 trong báo cáo〕

```mermaid
flowchart TD
    START(["Khách hàng mở hồ sơ xe"])
    SELECT["Chọn xe cần theo dõi"]
    CREATE["Nhập tiêu đề lịch nhắc"]
    CONDITION["Nhập ngày đến hạn, mốc km<br/>hoặc cả hai"]
    VALID{"Có ít nhất một điều kiện<br/>ngày hoặc kilomet?"}
    INVALID["Hiển thị lỗi:<br/>cần ngày hoặc mốc kilomet"]
    SAVE["Gửi yêu cầu tạo lịch nhắc"]
    OWNER{"Xe có thuộc tài khoản<br/>đang đăng nhập?"}
    DENY["Backend từ chối yêu cầu"]
    DB[("Lưu lịch nhắc<br/>owner · vehicle · title<br/>due_date · due_odometer_km<br/>is_completed = false")]
    LOAD["Tải / làm mới hồ sơ xe<br/>và danh sách lịch nhắc"]
    COMPLETE{"Lịch nhắc đã<br/>hoàn thành?"}
    DONE["Hiển thị: Đã hoàn thành<br/>Không tính là đến hạn"]
    CHECK{"Ngày đến hạn <= hôm nay<br/>HOẶC<br/>km hiện tại >= km đến hạn?"}
    DUE["Hiển thị cảnh báo:<br/>Đến hạn"]
    UPCOMING["Hiển thị lịch dự kiến:<br/>Chưa đến hạn"]
    USER_DONE["Khách hàng chọn Hoàn thành"]
    PATCH["Gửi yêu cầu cập nhật hoàn thành"]
    UPDATE["Backend kiểm tra chủ sở hữu<br/>và cập nhật is_completed = true"]
    END(["Làm mới hồ sơ và trạng thái"])
    LIMIT["Không gửi push / SMS / email nền.<br/>Trạng thái được tính khi dữ liệu<br/>được tải hoặc giao diện được dựng."]

    START --> SELECT --> CREATE --> CONDITION --> VALID
    VALID -- "Không" --> INVALID --> CONDITION
    VALID -- "Có" --> SAVE --> OWNER
    OWNER -- "Không" --> DENY
    OWNER -- "Có" --> DB --> LOAD --> COMPLETE
    COMPLETE -- "Có" --> DONE --> END
    COMPLETE -- "Không" --> CHECK
    CHECK -- "Có" --> DUE --> USER_DONE
    CHECK -- "Không" --> UPCOMING --> USER_DONE
    USER_DONE --> PATCH --> UPDATE --> DB
    LOAD -.-> LIMIT
```

---

## Sơ đồ 3 — Tra cứu trung tâm trên bản đồ

〔Dùng cho Hình 3.4 trong báo cáo〕

```mermaid
flowchart TD
    START(["Khách hàng mở Trung tâm dịch vụ"])
    REQUEST["Ứng dụng gọi API:<br/>cửa hàng đang hoạt động<br/>tại TP. Hồ Chí Minh"]
    API["FastAPI truy vấn danh bạ cửa hàng"]
    DB[("PostgreSQL<br/>Tên · hãng · địa chỉ<br/>tọa độ · điện thoại · map URL")]
    RESPONSE["API trả danh sách trung tâm"]
    MAP["Ứng dụng hiển thị lớp bản đồ<br/>OpenStreetMap HOT"]
    FILTER["Tìm kiếm theo tên / hãng / đường<br/>Lọc theo hãng / khu vực"]
    MAPPABLE{"Điểm có tọa độ<br/>được phép ghim?"}
    MARKER["Hiển thị ghim trên bản đồ"]
    LIST_ONLY["Vẫn hiển thị trong danh sách<br/>Không đặt ghim chính xác"]
    SELECT{"Khách chọn trung tâm<br/>ở bản đồ hay danh sách?"}
    DETAIL["Hiển thị chi tiết:<br/>tên · hãng · địa chỉ<br/>độ chính xác tọa độ · điện thoại"]
    CALL{"Khách chọn gọi điện?"}
    PHONE["Mở chức năng gọi của thiết bị"]
    DIRECTIONS{"Khách chọn tìm trên Google Maps?"}
    GOOGLE["Mở Google Maps bên ngoài<br/>để tìm địa chỉ trung tâm"]
    CONTINUE(["Quay lại ứng dụng"])
    LIMIT["Chưa xin vị trí GPS khách hàng;<br/>chưa tính khoảng cách / thời gian;<br/>chưa vẽ tuyến đường trong EV Care."]

    START --> REQUEST --> API --> DB --> API
    API --> RESPONSE --> MAP --> FILTER --> MAPPABLE
    MAPPABLE -- "Có" --> MARKER --> SELECT
    MAPPABLE -- "Không" --> LIST_ONLY --> SELECT
    SELECT --> DETAIL --> CALL
    CALL -- "Có" --> PHONE --> CONTINUE
    CALL -- "Không" --> DIRECTIONS
    PHONE --> DIRECTIONS
    DIRECTIONS -- "Có" --> GOOGLE --> CONTINUE
    DIRECTIONS -- "Không" --> CONTINUE
    MAP -.-> LIMIT
```

---

## Sơ đồ 4 — Các thực thể dữ liệu xe và bảo dưỡng

〔Dùng bổ sung nếu báo cáo cần mô tả mô hình dữ liệu liên quan đến xe〕

```mermaid
erDiagram
    USER ||--o{ VEHICLE : "so huu"
    USER ||--o{ MAINTENANCE_REMINDER : "tao"
    VEHICLE ||--o{ MAINTENANCE_REMINDER : "co lich nhac"
    USER ||--o{ APPOINTMENT : "dat"
    VEHICLE ||--o{ APPOINTMENT : "duoc bao duong"
    STORE ||--o{ APPOINTMENT : "tiep nhan"
    APPOINTMENT ||--o| SERVICE_LOG : "hoan tat tao"
    SERVICE_LOG ||--o{ SERVICE_DETAIL : "gom"
    SERVICE_LOG ||--o| INVOICE_PAYMENT : "thanh toan"

    USER {
        uuid id PK
        string email
        string role
    }

    VEHICLE {
        uuid id PK
        uuid owner_id FK
        string frame_number UK
        string vehicle_brand
        string vehicle_model
        int battery_health
        int odometer_km
        date purchase_date
        date warranty_expiry
    }

    MAINTENANCE_REMINDER {
        uuid id PK
        uuid owner_id FK
        uuid vehicle_id FK
        string title
        date due_date
        int due_odometer_km
        boolean is_completed
    }

    STORE {
        uuid id PK
        string store_name
        string address
        float latitude
        float longitude
        string location_precision
        string status
    }

    APPOINTMENT {
        uuid id PK
        uuid customer_id FK
        uuid vehicle_id FK
        uuid store_id FK
        datetime schedule_time
        string current_status
        string service_type
    }

    SERVICE_LOG {
        uuid id PK
        uuid appointment_id FK
        float total_amount
        datetime completed_at
    }

    SERVICE_DETAIL {
        uuid id PK
        uuid service_log_id FK
        uuid part_id FK
        int quantity
        float price_applied
    }

    INVOICE_PAYMENT {
        uuid id PK
        uuid appointment_id FK
        uuid invoice_id FK
        float amount
        string payment_method
        string payment_status
    }
```

> Sơ đồ ERD ở trên chỉ chọn các thực thể liên quan trực tiếp đến hồ sơ xe và bảo dưỡng. Các tên `id` trong mô hình vật lý cần được đối chiếu với tên cột thực tế trong cơ sở dữ liệu trước khi dùng làm sơ đồ ERD chính thức. Nếu giảng viên yêu cầu ERD chính xác toàn bộ hệ thống, hãy xuất schema PostgreSQL và bổ sung các thực thể còn lại thay vì suy rộng từ sơ đồ khái niệm này.

---

## Sơ đồ 5 — WBS dự án DACN EV Care (6 nhóm)

```mermaid
flowchart TD
    ROOT["1. DỰ ÁN EV CARE"]
    ROOT --> A["1.1 Phân tích và thiết kế"]
    ROOT --> B["1.2 Xây dựng backend"]
    ROOT --> C["1.3 Xây dựng frontend"]
    ROOT --> D["1.4 Hoàn thiện nghiệp vụ"]
    ROOT --> E["1.5 Tích hợp và kiểm thử"]
    ROOT --> F["1.6 Triển khai và báo cáo"]

    A --> A1["1.1.1 Khảo sát yêu cầu và phạm vi"]
    A --> A2["1.1.2 Phân tích vai trò và quyền"]
    A --> A3["1.1.3 Thiết kế PostgreSQL / ERD"]
    A --> A4["1.1.4 Thiết kế kiến trúc và giao diện"]
    A1 ~~~ A2 ~~~ A3 ~~~ A4

    B --> B1["1.2.1 Model và migration dữ liệu"]
    B --> B2["1.2.2 Xác thực và phân quyền"]
    B --> B3["1.2.3 API xe, người dùng, cửa hàng"]
    B --> B4["1.2.4 API lịch hẹn và dịch vụ"]
    B --> B5["1.2.5 Phụ tùng, tồn kho, thanh toán"]
    B1 ~~~ B2 ~~~ B3 ~~~ B4 ~~~ B5

    C --> C1["1.3.1 Đăng nhập và hồ sơ"]
    C --> C2["1.3.2 Trang chủ theo vai trò"]
    C --> C3["1.3.3 Hồ sơ xe và nhắc bảo dưỡng"]
    C --> C4["1.3.4 Đặt lịch và danh bạ trung tâm"]
    C --> C5["1.3.5 Quản lý dịch vụ và tồn kho"]
    C1 ~~~ C2 ~~~ C3 ~~~ C4 ~~~ C5

    D --> D1["1.4.1 Báo giá và duyệt báo giá"]
    D --> D2["1.4.2 Trạng thái và hoàn tất sửa chữa"]
    D --> D3["1.4.3 Nhật ký và ảnh minh chứng"]
    D --> D4["1.4.4 Hóa đơn và thanh toán"]
    D1 ~~~ D2 ~~~ D3 ~~~ D4

    E --> E1["1.5.1 Kết nối Flutter / API"]
    E --> E2["1.5.2 Kiểm thử backend và frontend"]
    E --> E3["1.5.3 Kiểm tra quyền theo vai trò"]
    E --> E4["1.5.4 Kiểm thử luồng dịch vụ E2E"]
    E1 ~~~ E2 ~~~ E3 ~~~ E4

    F --> F1["1.6.1 Cấu hình môi trường chạy"]
    F --> F2["1.6.2 Sao lưu và kiểm tra dữ liệu"]
    F --> F3["1.6.3 Chuẩn bị dữ liệu demo"]
    F --> F4["1.6.4 Hoàn thiện báo cáo và hướng dẫn"]
    F1 ~~~ F2 ~~~ F3 ~~~ F4
```

WBS giữ sáu nhóm chính trên một hàng; mỗi nhóm có các child nối tiếp thành cột dọc phía dưới.

## Sơ đồ 6 — PERT DACN và đường găng mẫu

Ước lượng mẫu theo ngày làm việc từ kế hoạch trong ảnh; nhóm xác nhận lại. Đường găng dự kiến 27 ngày; nhánh Flutter có dự trữ 6 ngày.

```mermaid
flowchart LR
    A["A. Phân tích và phân quyền<br/>3 ngày"]
    B["B. Thiết kế kiến trúc và ERD<br/>3 ngày"]
    C["C. Thiết kế UI Flutter (4 vai trò)<br/>3 ngày"]
    D["D. Auth OTP và xe / cửa hàng<br/>4 ngày"]
    E["E. API đặt lịch, báo giá và kho<br/>6 ngày"]
    F["F. SePay webhook và ảnh minh chứng<br/>4 ngày"]
    G["G. Code Flutter và bản đồ OSM<br/>8 ngày"]
    H["H. Tích hợp và kiểm thử E2E<br/>5 ngày"]
    I["I. Đóng gói demo và báo cáo<br/>2 ngày"]

    A --> B --> D --> E --> F --> H --> I
    A --> C --> G --> H

    classDef critical fill:#ffe4e6,stroke:#dc2626,stroke-width:2px,color:#111827
    classDef secondary fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#111827
    class A,B,D,E,F,H,I critical
    class C,G secondary
    linkStyle 0,1,2,3,4,5 stroke:#dc2626,stroke-width:2px
    linkStyle 6,7,8 stroke:#2563eb,stroke-width:2px
```

**Đường găng (đỏ):** `A → B → D → E → F → H → I = 27 ngày làm việc`.  
**Đường phụ (xanh):** `A → C → G → H → I = 21 ngày`; dự trữ nhánh Flutter là `27 − 21 = 6 ngày`.
