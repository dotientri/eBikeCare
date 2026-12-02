# Bộ hồ sơ Trello và Mermaid — Đề tài EV Care (DACN)

Tài liệu này dựng kế hoạch môn Quản lý dự án dựa trên nhánh **DACN** trong mã nguồn hiện có: ứng dụng Flutter, REST API FastAPI/Python và PostgreSQL. Nội dung tập trung vào sản phẩm DACN; không gộp DNT vào phạm vi.

> **Điền trước khi nộp:** tên thành viên, giảng viên, ngày bắt đầu/kết thúc, ngân sách nếu môn yêu cầu, rubric, môi trường demo và các chức năng nhóm thực sự cam kết. Không dùng tài khoản, mật khẩu, token, chuỗi kết nối hay dữ liệu khách hàng thật trong Trello/báo cáo/sơ đồ.

## 1. Kết quả kiểm kê DACN dùng để lập kế hoạch

Các nhóm chức năng nhìn thấy trong backend và frontend:

- Tài khoản, hồ sơ, xác thực và phân quyền theo vai trò: khách hàng (`user`), nhân viên (`staff`), quản lý cửa hàng (`store_manager`), quản trị viên (`admin`).
- Hồ sơ xe, số km, lịch sử dịch vụ và lịch nhắc bảo dưỡng theo ngày hoặc số km.
- Danh sách cửa hàng/trung tâm, thông tin liên hệ/vị trí; giao diện bản đồ dùng dữ liệu vị trí và mở tìm kiếm địa chỉ bên ngoài.
- Đặt lịch, báo giá, khách hàng quyết định báo giá, cập nhật trạng thái và hoàn tất dịch vụ.
- Nhật ký dịch vụ: nhân viên hoàn tất, chẩn đoán, công việc đã làm, phụ tùng, số tiền, xe/khách/cửa hàng.
- Danh mục phụ tùng, đánh giá phụ tùng, tồn kho theo cửa hàng.
- Ảnh minh chứng sửa chữa.
- Hóa đơn, lựa chọn phương thức thanh toán, chế độ thử nghiệm và xử lý webhook theo cấu hình.
- Yêu cầu hỗ trợ và báo cáo doanh thu cho quản lý/quản trị viên.

**Đã xác minh ở mức dự án:** có 72 test backend DACN và 5 test Flutter DACN đã đạt ở lần chạy trước. Đây là kết quả tại thời điểm kiểm thử trước, không thay thế cho việc chạy lại khi nghiệm thu. Luồng đặt lịch → đang sửa → hoàn tất → nhật ký đã được kiểm thử E2E; E2E dùng phụ tùng tồn kho thật chưa được xác nhận. Không trình bày các chức năng đã có như “do nhóm vừa phát triển” nếu nhóm chỉ kế thừa; ghi rõ phần kế thừa, phần chỉnh sửa và bằng chứng tương ứng.

## 2. Cách tạo bảng Trello

### Tên và mô tả bảng

**Tên bảng:** `EV Care DACN — Quản lý dự án`

**Mô tả bảng:**  
`Theo dõi phạm vi, tiến độ, rủi ro, chất lượng và nghiệm thu đề tài EV Care (DACN: Flutter + FastAPI/Python + PostgreSQL). Chỉ chuyển thẻ sang Done khi có bằng chứng; không lưu bí mật hoặc dữ liệu cá nhân. Ngày hạn và người phụ trách phải được nhóm xác nhận.`

### Danh sách (Lists), theo thứ tự

1. `Product Backlog` — mọi công việc đã nhận diện, chưa sẵn sàng làm.
2. `Ready` — yêu cầu rõ, có người nhận hoặc đã sẵn sàng giao.
3. `In Progress` — đang thực hiện; giới hạn WIP theo sức nhóm.
4. `Review` — chờ review tài liệu/code hoặc góp ý giảng viên.
5. `Testing / Acceptance` — đang kiểm thử hoặc đối chiếu tiêu chí nghiệm thu.
6. `Blocked` — ghi rõ lý do, ai cần hỗ trợ, bước gỡ vướng.
7. `Done` — hoàn tất và có đường dẫn/bằng chứng.

Luồng thông thường: `Product Backlog → Ready → In Progress → Review → Testing / Acceptance → Done`. Nếu cần sửa lại, đưa thẻ về `In Progress`; không đánh dấu hoàn tất chỉ vì đã viết code.

### Labels

- `PM & phạm vi`
- `Yêu cầu`
- `Thiết kế / Mermaid`
- `Flutter`
- `Backend / FastAPI`
- `PostgreSQL`
- `Tích hợp`
- `Kiểm thử`
- `Báo cáo / thuyết trình`
- `Rủi ro / Blocked`

### Quy tắc cho mỗi thẻ

Mỗi thẻ cần có:

1. Tiêu đề bắt đầu bằng động từ.
2. Mô tả: mục tiêu, phạm vi, người dùng liên quan, điều không làm.
3. Checklist công việc.
4. Tiêu chí nghiệm thu có thể kiểm tra.
5. Phụ thuộc (liên kết thẻ trước đó nếu Trello hỗ trợ).
6. Người phụ trách và ngày hạn **do nhóm tự điền sau khi thống nhất**.
7. Bằng chứng: PR/commit, test report, ảnh màn hình, tài liệu hoặc biên bản.

Đặt tên thẻ theo mẫu: `[PM] ...`, `[REQ] ...`, `[DESIGN] ...`, `[API] ...`, `[APP] ...`, `[DB] ...`, `[TEST] ...`, `[DOC] ...`.

## 3. Prompt sẵn dùng cho Trello AI

Mở bảng `EV Care DACN — Quản lý dự án`, bật chức năng AI nếu tài khoản có, rồi dán toàn bộ prompt này. AI có thể không có quyền tạo hàng loạt thẻ; kiểm tra bảng sau khi chạy và tạo thủ công các thẻ còn thiếu.

```text
Hãy đóng vai trò trợ lý quản lý dự án phần mềm. Tổ chức bảng Trello môn Quản lý dự án cho đề tài EV Care, chỉ lấy nhánh DACN làm phạm vi.

BỐI CẢNH ĐÃ KIỂM KÊ:
- Ứng dụng Flutter; backend REST API FastAPI/Python; PostgreSQL.
- Vai trò hệ thống gồm khách hàng (user), nhân viên (staff), quản lý cửa hàng (store_manager), quản trị viên (admin).
- Các nhóm chức năng trong mã nguồn: tài khoản/phân quyền; hồ sơ xe; cửa hàng/trung tâm; đặt lịch và báo giá; xử lý và hoàn tất dịch vụ; nhật ký dịch vụ; phụ tùng/tồn kho/đánh giá; ảnh minh chứng sửa chữa; lịch nhắc bảo dưỡng; hóa đơn/thanh toán; yêu cầu hỗ trợ; báo cáo doanh thu.
- Đây là sản phẩm đã có mã nguồn và có phần kế thừa. Phải phân biệt công việc kiểm kê/kế thừa với công việc nhóm dự định làm hoặc đã thực sự sửa. Không tuyên bố mọi chức năng là mới phát triển.
- DACN dùng PostgreSQL. Không đưa DNT vào phạm vi của bảng này.
- Có kết quả kiểm thử trước đây, nhưng phải chạy lại ở giai đoạn nghiệm thu và đính kèm bằng chứng hiện tại.

TẠO CÁC LIST ĐÚNG THỨ TỰ:
Product Backlog, Ready, In Progress, Review, Testing / Acceptance, Blocked, Done.

TẠO CÁC LABEL:
PM & phạm vi; Yêu cầu; Thiết kế / Mermaid; Flutter; Backend / FastAPI; PostgreSQL; Tích hợp; Kiểm thử; Báo cáo / thuyết trình; Rủi ro / Blocked.

TẠO THẺ THEO CÁC NHÓM:
1. Khởi động: xác nhận rubric; lập Project Charter; xác định mục tiêu đo được; xác định phạm vi trong/ngoài; lập danh sách stakeholder; thống nhất phân công và cách giao tiếp.
2. Kế hoạch: tạo WBS; lập tiến độ/mốc sau khi biết hạn nộp; lập ma trận RACI; lập risk register; kế hoạch chất lượng; kế hoạch kiểm thử; kế hoạch cấu hình và quản lý thay đổi.
3. Phân tích: kiểm kê chức năng DACN theo bằng chứng; chốt actor/yêu cầu; viết use case; tiêu chí nghiệm thu; xác nhận các luồng chính và giới hạn hệ thống.
4. Thiết kế: sơ đồ bối cảnh; Use Case Diagram; WBS dạng Mermaid; kiến trúc triển khai; ERD đủ bảng; Activity Diagram đặt lịch/hoàn tất; Sequence Diagram hoàn tất và thanh toán; State Diagram trạng thái lịch. Kiểm tra sơ đồ khớp mã nguồn và schema.
5. Sản phẩm: xác minh hoặc hoàn thiện Flutter; xác minh hoặc hoàn thiện API; xác minh schema/migration PostgreSQL; tích hợp; ghi rõ phần kế thừa và phần thay đổi. Chỉ tạo thẻ phát triển cụ thể sau khi nhóm chốt backlog thực tế.
6. Kiểm thử: chạy test backend; chạy Flutter tests/analyze; kiểm tra quyền theo vai trò; test API/DB; kiểm thử tích hợp; kiểm thử luồng dịch vụ đầu cuối; kiểm thử lỗi/biên; ghi nhận và sửa lỗi; nghiệm thu.
7. Bàn giao: báo cáo; hướng dẫn cài đặt/chạy; hướng dẫn demo; slide; kịch bản demo; lưu bằng chứng; tổng kết bài học.

MỖI THẺ PHẢI CÓ:
- Mục tiêu và đầu ra cụ thể.
- Checklist việc nhỏ.
- Tiêu chí nghiệm thu có thể xác minh.
- Phụ thuộc thực tế.
- Label phù hợp.
- Trường [CẦN ĐIỀN] cho người phụ trách, ngày hạn, thời lượng, mức ưu tiên, ngân sách và % tiến độ khi chưa được nhóm cung cấp.
- Yêu cầu gắn link/ảnh/test report/biên bản làm bằng chứng trước khi chuyển Done.

KHÔNG ĐƯỢC:
- Bịa thành viên, ngày bắt đầu/hạn nộp, thời lượng, ngân sách, phần trăm tiến độ, rubric hoặc mức độ hoàn thành.
- Tự đưa thẻ vào Done nếu chưa có bằng chứng xác minh.
- Đưa mật khẩu, token, email/điện thoại khách thật, dữ liệu database hay secret lên Trello.
- Khẳng định production, thanh toán thật, thông báo nền tự động, định vị GPS/tính khoảng cách, hay chức năng chưa được kiểm chứng.
- Gộp các vai trò thành một actor; phải thể hiện quyền khác nhau.

Tạo thẻ trước trong Product Backlog, giữ các ngày và người phụ trách ở trạng thái [CẦN ĐIỀN]. Kết thúc bằng báo cáo số list/thẻ đã tạo, mục nào không thực hiện được và thông tin nhóm còn phải bổ sung.
```

## 4. Backlog Trello chi tiết

Tạo các thẻ sau trong `Product Backlog`. Nhãn viết trong ngoặc vuông. Mọi thẻ cần điền thành viên/ngày hạn sau khi nhóm thống nhất.

| ID / Tiêu đề thẻ | Nội dung, checklist và tiêu chí nghiệm thu | Nhãn / Phụ thuộc |
|---|---|---|
| PM-01 — Xác nhận rubric và yêu cầu môn học | Thu thập rubric, định dạng báo cáo, số sơ đồ, yêu cầu Trello, demo, deadline. **Nghiệm thu:** checklist đối chiếu rubric có người xác nhận; không còn mục yêu cầu chưa được gán. | PM & phạm vi |
| PM-02 — Lập Project Charter | Ghi vấn đề, mục tiêu, lợi ích, phạm vi sơ bộ, stakeholder, ràng buộc, giả định, tiêu chí thành công. **Nghiệm thu:** được nhóm/giảng viên rà soát; mục chưa biết gắn `[CẦN XÁC NHẬN]`. | PM & phạm vi; phụ thuộc PM-01 |
| PM-03 — Chốt mục tiêu và tiêu chí thành công | Đặt mục tiêu đo lường được theo rubric và kết quả có thể demo; không tự đặt chỉ số nếu chưa thống nhất. | PM & phạm vi; phụ thuộc PM-01 |
| PM-04 — Chốt phạm vi trong và ngoài | Lập danh sách chức năng DACN sẽ trình bày, phần kế thừa, phần nhóm sửa/làm; liệt kê ngoài phạm vi (ví dụ production nếu không triển khai). | PM & phạm vi; Yêu cầu; phụ thuộc PM-02 |
| PM-05 — Xác định stakeholder và RACI | Ghi giảng viên, nhóm, người dùng demo và trách nhiệm theo tên đã xác nhận. RACI phải có người chịu trách nhiệm cuối cùng cho từng đầu ra. | PM & phạm vi; phụ thuộc PM-01 |
| PM-06 — Tạo WBS và từ điển WBS | Phân rã deliverable đến gói việc giao được; ghi mã, mô tả, đầu ra, tiêu chí done. **Nghiệm thu:** mọi đầu ra trong rubric nằm trong WBS. | PM & phạm vi; Thiết kế / Mermaid; phụ thuộc PM-04 |
| PM-07 — Lập lịch và mốc kiểm soát | Ước lượng cùng nhóm, xác định phụ thuộc, mốc review/test/demo. **Không điền ngày trước khi biết deadline/lịch nhóm.** | PM & phạm vi; phụ thuộc PM-06 |
| PM-08 — Lập Risk Register | Với mỗi rủi ro ghi nguyên nhân, xác suất/ảnh hưởng do nhóm đánh giá, dấu hiệu, ứng phó, owner, trạng thái. Xem danh sách rủi ro ở mục 5. | PM & phạm vi; Rủi ro / Blocked; phụ thuộc PM-02 |
| PM-09 — Lập kế hoạch giao tiếp và báo cáo | Chốt kênh, nhịp họp, quy tắc cập nhật Trello, cách báo vướng và lưu biên bản. | PM & phạm vi; phụ thuộc PM-05 |
| PM-10 — Lập kế hoạch chất lượng và thay đổi | Quy định review, naming/versioning, Definition of Done, cách ghi bug, phê duyệt thay đổi phạm vi. | PM & phạm vi; phụ thuộc PM-06 |
| REQ-01 — Kiểm kê chức năng DACN | Đối chiếu frontend, API, database và test; đánh dấu `Có bằng chứng / Có nhưng chưa xác minh / Chưa có`. | Yêu cầu; phụ thuộc PM-04 |
| REQ-02 — Xác định actor và quyền | Mô tả user, staff, store_manager, admin; xác nhận thao tác và phạm vi dữ liệu từng vai trò từ API/UI. | Yêu cầu; phụ thuộc REQ-01 |
| REQ-03 — Viết yêu cầu chức năng và phi chức năng | Ghi ID, mô tả, actor, ưu tiên do nhóm thống nhất, tiêu chí nghiệm thu. NFR cần rubric/đo đạc; không tự khẳng định tải hoặc bảo mật đã đạt. | Yêu cầu; phụ thuộc REQ-01 |
| REQ-04 — Mô tả quy trình nghiệp vụ và use case | Đặt lịch, báo giá/duyệt, sửa chữa, phụ tùng, hoàn tất, hóa đơn/thanh toán, lịch nhắc và hỗ trợ. | Yêu cầu; phụ thuộc REQ-02, REQ-03 |
| DESIGN-01 — Vẽ sơ đồ bối cảnh | Dùng Mermaid 01; rà actor/ngoại hệ với đúng tích hợp đang có. | Thiết kế / Mermaid; phụ thuộc REQ-02 |
| DESIGN-02 — Vẽ Use Case Diagram | Dùng Mermaid 02; kiểm tra quyền từng actor theo route/UI. | Thiết kế / Mermaid; phụ thuộc REQ-04 |
| DESIGN-03 — Vẽ WBS | Dùng Mermaid 03 và so với Trello/rubric. | Thiết kế / Mermaid; phụ thuộc PM-06 |
| DESIGN-04 — Vẽ kiến trúc triển khai | Dùng Mermaid 04; rà cấu hình thực tế, không ghi secret/URL nội bộ. | Thiết kế / Mermaid; phụ thuộc REQ-01 |
| DESIGN-05 — Vẽ ERD PostgreSQL | Dùng Mermaid 05; đối chiếu `DACN/backup.sql` và model; đánh dấu rõ quan hệ do ứng dụng kiểm soát thay vì DB constraint. | Thiết kế / Mermaid; PostgreSQL; phụ thuộc REQ-01 |
| DESIGN-06 — Vẽ Activity Diagram dịch vụ | Dùng Mermaid 06; kiểm tra trạng thái và điều kiện duyệt báo giá/phụ tùng. | Thiết kế / Mermaid; phụ thuộc REQ-04 |
| DESIGN-07 — Vẽ Sequence Diagram hoàn tất dịch vụ | Dùng Mermaid 07; thể hiện nhánh lỗi/rollback và actor phù hợp. | Thiết kế / Mermaid; phụ thuộc DESIGN-04, DESIGN-05 |
| DESIGN-08 — Vẽ State Diagram lịch dịch vụ | Dùng Mermaid 08; xác nhận chuyển trạng thái được service cho phép. | Thiết kế / Mermaid; phụ thuộc REQ-04 |
| APP-01 — Rà soát màn hình Flutter theo vai trò | Kiểm tra đăng nhập, màn hình khách, cửa hàng, lịch, nhật ký, phụ tùng, hỗ trợ; ghi ảnh lỗi và trạng thái. | Flutter; phụ thuộc REQ-01, REQ-02 |
| API-01 — Rà soát API và quyền truy cập | Đối chiếu endpoint với OpenAPI/router; kiểm tra 401/403/404/409 và quyền theo vai trò. | Backend / FastAPI; phụ thuộc REQ-02 |
| DB-01 — Xác minh schema và migration | So sánh models với PostgreSQL/schema bootstrap; kiểm tra FK/unique/nullability và migration. Không dùng dữ liệu thật trong ảnh/báo cáo. | PostgreSQL; phụ thuộc DESIGN-05 |
| INT-01 — Kiểm tra cấu hình Flutter → API | Xác minh endpoint dev/test theo config; không commit URL/token/secret; ghi môi trường dùng khi demo. | Tích hợp; Flutter; Backend / FastAPI |
| INT-02 — Kiểm tra API ↔ PostgreSQL | Chạy health/read-write checks an toàn trên test DB; ghi cách khôi phục dữ liệu. | Tích hợp; PostgreSQL |
| TEST-01 — Lập ma trận kiểm thử | Bao phủ vai trò × chức năng × điều kiện thành công/thất bại; xác định test data an toàn và expected result. | Kiểm thử; phụ thuộc REQ-03, REQ-04 |
| TEST-02 — Chạy backend tests | Chạy pytest phù hợp môi trường; lưu lệnh, commit, số pass/fail, log đã loại bí mật. | Kiểm thử; Backend / FastAPI; phụ thuộc TEST-01 |
| TEST-03 — Chạy Flutter tests và analyze | Chạy test/analyze; tách lỗi mới khỏi lint tồn tại; đính kèm output. | Kiểm thử; Flutter; phụ thuộc TEST-01 |
| TEST-04 — Kiểm thử quyền theo vai trò | Dùng tài khoản thử; xác minh chỉ xem/sửa đúng dữ liệu và cửa hàng được phép. | Kiểm thử; phụ thuộc TEST-01, API-01 |
| TEST-05 — Kiểm thử luồng dịch vụ E2E | Đặt lịch → trạng thái → báo giá/duyệt nếu dùng → hoàn tất → nhật ký/hóa đơn. Dùng dữ liệu thử, xóa theo quy trình đã kiểm tra. | Kiểm thử; phụ thuộc INT-01, INT-02 |
| TEST-06 — Kiểm thử phụ tùng và tồn kho | Dùng tồn kho test có thể phục hồi; kiểm tra đủ hàng/thiếu hàng/rollback; không giảm tồn kho thật. | Kiểm thử; PostgreSQL; phụ thuộc TEST-05 |
| TEST-07 — Theo dõi và sửa lỗi nghiệm thu | Mỗi bug có bước tái hiện, expected/actual, mức ảnh hưởng, bằng chứng, retest. | Kiểm thử; phụ thuộc TEST-02–TEST-06 |
| DOC-01 — Viết báo cáo theo rubric | Chèn phạm vi, WBS, lịch, sơ đồ, test evidence, hạn chế, phần kế thừa/phần nhóm làm; đánh số hình/bảng. | Báo cáo / thuyết trình; phụ thuộc PM-01, PM-04, DESIGN-01–08, TEST-01–07 |
| DOC-02 — Viết hướng dẫn chạy và demo | Môi trường, cấu hình không bí mật, cách khởi động, luồng demo, cách xử lý lỗi. | Báo cáo / thuyết trình; phụ thuộc INT-01, INT-02, TEST-05 |
| DOC-03 — Chuẩn bị slide và kịch bản trình bày | Phân thời gian, người nói, demo dự phòng bằng ảnh/video không chứa dữ liệu nhạy cảm. | Báo cáo / thuyết trình; phụ thuộc DOC-01, DOC-02 |
| ACCEPT-01 — Đối chiếu nghiệm thu với rubric | Đi từng tiêu chí, gắn bằng chứng và người xác nhận; lập danh sách còn thiếu. | Báo cáo / thuyết trình; Kiểm thử; phụ thuộc PM-01, DOC-01, TEST-01 |
| ACCEPT-02 — Tổng kết và đóng dự án | Chốt phiên bản bàn giao, lưu artefact, nêu bài học/rủi ro còn lại và xác nhận nhóm. | PM & phạm vi; phụ thuộc ACCEPT-01 |

### Definition of Done cho bảng

Chỉ chuyển thẻ vào `Done` khi:

- Đầu ra của thẻ tồn tại và đáp ứng mô tả.
- Tiêu chí nghiệm thu được kiểm tra.
- Bằng chứng đã gắn hoặc liên kết trong thẻ.
- Phụ thuộc cần thiết đã hoàn tất.
- Không còn lỗi nghiêm trọng chưa ghi nhận.
- Người review/nhóm xác nhận.

## 5. Quản lý rủi ro — khởi tạo Risk Register

Đây là rủi ro cần **đánh giá lại**, không phải xác suất/độ ảnh hưởng đã được đo.

| ID | Rủi ro / nguyên nhân | Tác động nếu xảy ra | Ứng phó / dấu hiệu theo dõi |
|---|---|---|---|
| R1 | Chưa biết deadline hoặc rubric đầy đủ | Thiếu đầu ra hoặc dồn việc cuối kỳ | Xác nhận rubric/deadline đầu tiên; map mọi tiêu chí vào Trello |
| R2 | Phạm vi dự án rộng, chức năng kế thừa chưa phân biệt | Báo cáo tuyên bố sai đóng góp, vượt tiến độ | Kiểm kê chức năng; đánh dấu kế thừa/đã sửa/mới; duyệt scope change |
| R3 | Schema/migration giữa môi trường không đồng nhất | API lỗi hoặc mất dữ liệu khi demo | Sao lưu test DB; kiểm tra migration trên DB thử; có rollback |
| R4 | Dùng chung DB hoặc môi trường test với dữ liệu thật | Rò rỉ dữ liệu hoặc thay đổi tồn kho thật | Dùng test DB/tài khoản thử; không đưa thông tin thật vào artifacts |
| R5 | E2E phụ tùng có thể thay đổi số lượng tồn kho | Sai lệch tồn kho | Chỉ test trên fixture có thể phục hồi; xác minh cleanup |
| R6 | Cấu hình API/secret sai hoặc khác máy | Đăng nhập/tích hợp lỗi khi demo | Checklist môi trường; secret qua biến môi trường; kiểm tra endpoint trước demo |
| R7 | Thiếu phân công hoặc phụ thuộc không rõ | Công việc trễ hoặc trùng lặp | RACI, owner mỗi thẻ, review tiến độ định kỳ |
| R8 | Sơ đồ không khớp code/schema | Bị trừ điểm hoặc gây hiểu sai | Gắn người đối chiếu; version sơ đồ; review theo route/model/backup.sql |
| R9 | Thanh toán/SePay phụ thuộc cấu hình ngoài | Không demo được thanh toán thật | Nêu test/live mode đúng thực tế; chuẩn bị demo hóa đơn/TEST mode; không tuyên bố giao dịch thật |
| R10 | Tính năng đã có nhưng không có bằng chứng kiểm thử hiện tại | Không chứng minh được nghiệm thu | Chạy lại tests và E2E; lưu báo cáo/ảnh/commit an toàn |

Trong Trello, đặt xác suất, ảnh hưởng, owner, ngày rà soát thành `[CẦN NHÓM ĐÁNH GIÁ]`; không tự gán điểm.

## 6. Bộ mã Mermaid dùng trong draw.io

### Cách nhập mã

1. Mở `https://app.diagrams.net/` → tạo diagram mới, lưu file gốc `.drawio`.
2. Chọn **Arrange → Insert → Mermaid** (một số phiên bản: **Insert → Advanced → Mermaid**).
3. Copy **một khối** code, không copy dòng ```mermaid / ```; dán và chọn **Insert**.
4. Mỗi sơ đồ nên ở trang riêng; đặt tên trang theo số hình. Sau khi chỉnh, lưu `.drawio` và xuất PDF/PNG.
5. Mermaid tạo sơ đồ khởi đầu; kiểm tra lại căn chỉnh, cỡ chữ, đường nối và nội dung. So sánh code block với bản đã chèn trước khi nộp.

Các sơ đồ dưới đây dùng các cú pháp Mermaid chuẩn `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`. Nếu draw.io phiên bản của bạn không nhận cú pháp nào, giữ nguyên nội dung và vẽ bằng các shape tương ứng; không bỏ nhánh nghiệp vụ.

### Mermaid 01 — Sơ đồ bối cảnh

```mermaid
flowchart LR
    CUSTOMER["Khách hàng"]
    STAFF["Nhân viên cửa hàng"]
    MANAGER["Quản lý cửa hàng"]
    ADMIN["Quản trị viên"]
    MAP["OpenStreetMap / Google Maps<br/>dịch vụ bản đồ bên ngoài"]
    SEPAY["SePay / ngân hàng<br/>chỉ khi được cấu hình"]
    SYSTEM["EV Care DACN<br/>Ứng dụng Flutter + REST API"]

    CUSTOMER <-->|"hồ sơ, xe, lịch, lịch nhắc,<br/>hóa đơn, yêu cầu hỗ trợ"| SYSTEM
    STAFF <-->|"lịch được phân cửa hàng,<br/>báo giá, sửa chữa, minh chứng"| SYSTEM
    MANAGER <-->|"nhân sự/cửa hàng, tồn kho,<br/>lịch và báo cáo trong phạm vi quyền"| SYSTEM
    ADMIN <-->|"quản trị tài khoản, cửa hàng,<br/>danh mục và báo cáo"| SYSTEM
    SYSTEM <-->|"tải bản đồ / mở tìm địa chỉ ngoài ứng dụng"| MAP
    SYSTEM -.->|"tạo thông tin thanh toán / nhận webhook<br/>khi cấu hình và chạy đúng mode"| SEPAY

    NOTE["Không thể hiện production, định vị GPS khách,<br/>tính khoảng cách, thông báo nền tự động<br/>nếu chưa có bằng chứng triển khai."]
    SYSTEM -.-> NOTE
```

### Mermaid 02 — Use Case theo vai trò

```mermaid
flowchart LR
    CUSTOMER["Khách hàng"]
    STAFF["Nhân viên"]
    MANAGER["Quản lý cửa hàng"]
    ADMIN["Quản trị viên"]

    subgraph EV["EV Care DACN"]
        AUTH(("Đăng nhập / hồ sơ / đổi mật khẩu"))
        VEH(("Quản lý xe và số km"))
        REM(("Quản lý lịch nhắc bảo dưỡng"))
        STORE(("Tra cứu trung tâm dịch vụ"))
        BOOK(("Đặt và xem lịch dịch vụ"))
        QUOTE(("Xem / quyết định báo giá"))
        WORK(("Cập nhật trạng thái / hoàn tất dịch vụ"))
        LOG(("Xem nhật ký và hóa đơn"))
        PAY(("Chọn phương thức thanh toán"))
        PART(("Tra cứu phụ tùng / đánh giá"))
        SUPPORT(("Gửi yêu cầu hỗ trợ"))
        EVIDENCE(("Tải / xem ảnh minh chứng sửa chữa"))
        STOCK(("Quản lý tồn kho cửa hàng"))
        REPORT(("Xem báo cáo doanh thu"))
        USERS(("Quản lý tài khoản / vai trò"))
        CATALOG(("Quản lý cửa hàng / danh mục"))
        SUPPORT_ADMIN(("Phản hồi yêu cầu hỗ trợ"))
    end

    CUSTOMER --- AUTH
    CUSTOMER --- VEH
    CUSTOMER --- REM
    CUSTOMER --- STORE
    CUSTOMER --- BOOK
    CUSTOMER --- QUOTE
    CUSTOMER --- LOG
    CUSTOMER --- PAY
    CUSTOMER --- PART
    CUSTOMER --- SUPPORT
    STAFF --- AUTH
    STAFF --- BOOK
    STAFF --- QUOTE
    STAFF --- WORK
    STAFF --- LOG
    STAFF --- EVIDENCE
    MANAGER --- AUTH
    MANAGER --- BOOK
    MANAGER --- WORK
    MANAGER --- LOG
    MANAGER --- STOCK
    MANAGER --- REPORT
    MANAGER --- EVIDENCE
    ADMIN --- AUTH
    ADMIN --- USERS
    ADMIN --- CATALOG
    ADMIN --- STOCK
    ADMIN --- REPORT
    ADMIN --- SUPPORT_ADMIN
    ADMIN --- EVIDENCE
```

> Rà Use Case với UI và route trước khi nộp. Ví dụ, một thao tác có thể bị giới hạn theo `store_id`; không suy luận rằng mọi nhân viên đều có quyền trên mọi cửa hàng.

### Mermaid 03 — WBS dạng cây

```mermaid
flowchart TD
    ROOT["1. DỰ ÁN EV CARE DACN"]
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
    B --> B3["1.2.3 API người dùng, xe, cửa hàng"]
    B --> B4["1.2.4 API lịch hẹn, báo giá, dịch vụ"]
    B --> B5["1.2.5 API tồn kho, hóa đơn, thanh toán"]
    B1 ~~~ B2 ~~~ B3 ~~~ B4 ~~~ B5

    C --> C1["1.3.1 Đăng nhập và hồ sơ"]
    C --> C2["1.3.2 Dashboard khách hàng và cửa hàng"]
    C --> C3["1.3.3 Giao diện lịch hẹn và công việc"]
    C --> C4["1.3.4 Bản đồ trung tâm và hồ sơ xe"]
    C --> C5["1.3.5 Quản lý người dùng và báo cáo"]
    C1 ~~~ C2 ~~~ C3 ~~~ C4 ~~~ C5

    D --> D1["1.4.1 Báo giá và duyệt báo giá"]
    D --> D2["1.4.2 Task dịch vụ, checklist và tiến độ"]
    D --> D3["1.4.3 Bình luận và ảnh minh chứng"]
    D --> D4["1.4.4 Lịch sử dịch vụ và nhắc bảo dưỡng"]
    D1 ~~~ D2 ~~~ D3 ~~~ D4

    E --> E1["1.5.1 Kết nối Flutter / API"]
    E --> E2["1.5.2 Kiểm thử backend"]
    E --> E3["1.5.3 Kiểm thử giao diện"]
    E --> E4["1.5.4 Kiểm thử luồng E2E"]
    E1 ~~~ E2 ~~~ E3 ~~~ E4

    F --> F1["1.6.1 Cấu hình môi trường chạy"]
    F --> F2["1.6.2 Sao lưu và khôi phục dữ liệu"]
    F --> F3["1.6.3 Chuẩn bị dữ liệu demo"]
    F --> F4["1.6.4 Hoàn thiện tài liệu và báo cáo"]
    F1 ~~~ F2 ~~~ F3 ~~~ F4
```

WBS giữ sáu nhóm chính trên một hàng; mỗi nhóm có các child nối tiếp thành cột dọc phía dưới. Nhánh 1.6 mô tả triển khai/bàn giao, không hàm ý sản phẩm đã lên production.

### Mermaid 04 — Kiến trúc thành phần và triển khai

```mermaid
flowchart LR
    CUSTOMER["Khách hàng"]
    STAFF["Nhân viên / Quản lý"]
    ADMIN["Quản trị viên"]

    subgraph CLIENT["Ứng dụng"]
        FLUTTER["Flutter UI<br/>Android / Web theo cấu hình"]
        REPO["Repositories / API client"]
    end

    subgraph API["Backend DACN"]
        FASTAPI["FastAPI REST API<br/>JSON / JWT"]
        AUTH["Auth / phân quyền"]
        BIZ["Nghiệp vụ<br/>xe · lịch · dịch vụ · phụ tùng"]
        FILES["Dịch vụ ảnh minh chứng"]
        PAYMENTS["Hóa đơn / thanh toán / webhook"]
    end

    DB[("PostgreSQL<br/>users · stores · vehicles · appointments<br/>services_log · parts · inventory · payments")]
    STORAGE[("Lưu trữ tệp ảnh<br/>thư mục media cấu hình")]
    OSM["OpenStreetMap tile service"]
    GMAPS["Google Maps link"]
    EMAIL["Dịch vụ email magic link<br/>khi cấu hình"]
    SEPAY["SePay / VietQR<br/>khi cấu hình"]

    CUSTOMER --> FLUTTER
    STAFF --> FLUTTER
    ADMIN --> FLUTTER
    FLUTTER --> REPO -->|"HTTPS/REST JSON"| FASTAPI
    FASTAPI --> AUTH
    FASTAPI --> BIZ
    FASTAPI --> FILES
    FASTAPI --> PAYMENTS
    AUTH --> DB
    BIZ --> DB
    FILES -->|"lưu metadata photo_url"| DB
    FILES -->|"lưu/xóa nội dung ảnh"| STORAGE
    PAYMENTS --> DB
    FASTAPI -.->|"gửi magic link khi bật cấu hình"| EMAIL
    FLUTTER -.->|"tải tile bản đồ"| OSM
    FLUTTER -.->|"mở tìm kiếm địa chỉ bên ngoài"| GMAPS
    PAYMENTS -.->|"QR/webhook theo cấu hình và mode"| SEPAY
```

### Mermaid 05 — ERD PostgreSQL DACN

Các quan hệ dưới đây dựa trên FK/unique trong `DACN/backup.sql`. Một số ràng buộc nghiệp vụ (ví dụ chỉ một nhật ký hoàn tất cho một lịch) được API kiểm tra, không phải tất cả đều được bảo đảm bằng unique constraint trong schema.

```mermaid
erDiagram
    STORES ||--o{ USERS : "gan nhan su"
    USERS ||--o{ VEHICLES : "so huu"
    USERS ||--o{ APPOINTMENTS : "dat"
    USERS ||--o{ MAINTENANCE_REMINDERS : "tao"
    USERS ||--o{ SUPPORT_REQUESTS : "gui"
    USERS o|--o{ SERVICES_LOG : "hoan tat"
    USERS o|--o{ REPAIR_EVIDENCES : "tai len"
    USERS ||--o{ PART_REVIEWS : "viet"
    VEHICLES ||--o{ APPOINTMENTS : "duoc dat lich"
    VEHICLES ||--o{ MAINTENANCE_REMINDERS : "co nhac"
    STORES ||--o{ APPOINTMENTS : "tiep nhan"
    STORES ||--o{ STORE_INVENTORY : "quan ly ton"
    APPOINTMENTS ||--o{ SERVICES_LOG : "co nhat ky"
    APPOINTMENTS ||--o{ REPAIR_EVIDENCES : "co minh chung"
    APPOINTMENTS ||--o| INVOICE_PAYMENTS : "co thanh toan"
    SERVICES_LOG ||--o{ SERVICE_DETAILS : "gom phu tung"
    SERVICES_LOG ||--o| INVOICE_PAYMENTS : "la hoa don"
    PARTS ||--o{ SERVICE_DETAILS : "duoc su dung"
    PARTS ||--o{ STORE_INVENTORY : "duoc ton kho"
    PARTS ||--o{ PART_REVIEWS : "duoc danh gia"

    USERS {
        uuid id PK
        string full_name
        string email UK
        string phone_number UK
        string role
        boolean is_active
        uuid store_id FK
        boolean is_verified
    }
    STORES {
        uuid id PK
        string store_name
        string brand
        string address
        float latitude
        float longitude
        string phone_number
        string status
    }
    VEHICLES {
        uuid id PK
        uuid owner_id FK
        string frame_number UK
        string vehicle_brand
        string vehicle_model
        int battery_health
        int odometer_km
    }
    APPOINTMENTS {
        uuid id PK
        uuid customer_id FK
        uuid store_id FK
        uuid vehicle_id FK
        datetime schedule_time
        string current_status
        string service_type
        int odometer_km
        float quote_amount
        string quote_status
    }
    SERVICES_LOG {
        uuid id PK
        uuid appointment_id FK
        uuid completed_by FK
        float total_amount
        datetime completed_at
        string diagnosis
        string work_performed
    }
    SERVICE_DETAILS {
        uuid id PK
        uuid service_log_id FK
        uuid part_id FK
        int quantity
        float price_applied
    }
    PARTS {
        uuid id PK
        string brand
        string part_name
        float base_price
        boolean price_is_estimate
    }
    STORE_INVENTORY {
        uuid id PK
        uuid store_id FK
        uuid part_id FK
        int stock_quantity
        datetime last_updated
    }
    INVOICE_PAYMENTS {
        uuid id PK
        uuid appointment_id FK
        uuid invoice_id FK
        float amount
        string payment_method
        string payment_status
        string transfer_reference UK
        int sepay_transaction_id UK
    }
    MAINTENANCE_REMINDERS {
        uuid id PK
        uuid owner_id FK
        uuid vehicle_id FK
        string title
        date due_date
        int due_odometer_km
        boolean is_completed
    }
    SUPPORT_REQUESTS {
        uuid id PK
        uuid owner_id FK
        string subject
        string message
        string status
        string response
    }
    REPAIR_EVIDENCES {
        uuid id PK
        uuid appointment_id FK
        uuid uploaded_by FK
        string part_name
        string photo_url
        datetime uploaded_at
    }
    PART_REVIEWS {
        uuid id PK
        uuid part_id FK
        uuid user_id FK
        int rating
        string comment
        datetime updated_at
    }
```

### Mermaid 06 — Activity Diagram đặt lịch và hoàn tất dịch vụ

```mermaid
flowchart TD
    START(["Bắt đầu"])
    CUSTOMER["Khách chọn xe, cửa hàng,<br/>loại dịch vụ và thời gian"]
    VALIDATE{"Xe thuộc khách,<br/>cửa hàng mở và phù hợp hãng?"}
    REJECT["API từ chối yêu cầu"]
    CREATE["Tạo lịch với trạng thái PENDING"]
    STAFF["Nhân viên cửa hàng xem lịch"]
    ACCEPT["Chuyển lịch sang IN_PROGRESS"]
    QUOTE{"Có lập báo giá?"}
    SET_QUOTE["Nhân viên nhập số tiền và ghi chú báo giá"]
    DECISION["Khách chấp nhận hoặc từ chối báo giá"]
    APPROVED{"Báo giá được duyệt?"}
    CANCEL["Kết thúc theo quyết định / xử lý lịch"]
    WORK["Kiểm tra xe; ghi chẩn đoán,<br/>công việc và bằng chứng nếu có"]
    PARTS{"Có dùng phụ tùng?"}
    STOCK{"Tồn kho đủ tại cửa hàng?"}
    ROLLBACK["Từ chối hoàn tất; không trừ tồn kho<br/>khi giao dịch thất bại"]
    CONSUME["Ghi chi tiết phụ tùng<br/>và cập nhật tồn kho"]
    AMOUNT{"Số tiền cuối <= báo giá<br/>đã duyệt (nếu có)?"}
    CORRECT["Điều chỉnh báo giá hoặc số tiền<br/>theo quy trình nghiệp vụ"]
    COMPLETE["Tạo service log, gắn nhân viên,<br/>ghi diagnosis / work / tổng tiền"]
    INVOICE["Đánh dấu lịch COMPLETED;<br/>trả thông tin hóa đơn"]
    PAY["Khách chọn phương thức thanh toán"]
    PAID{"Thanh toán được xác nhận?"}
    UNPAID["Hóa đơn còn chưa thanh toán"]
    END(["Kết thúc"])

    START --> CUSTOMER --> VALIDATE
    VALIDATE -- "Không" --> REJECT --> END
    VALIDATE -- "Có" --> CREATE --> STAFF --> ACCEPT --> QUOTE
    QUOTE -- "Có" --> SET_QUOTE --> DECISION --> APPROVED
    APPROVED -- "Không" --> CANCEL --> END
    APPROVED -- "Có" --> WORK
    QUOTE -- "Không" --> WORK
    WORK --> PARTS
    PARTS -- "Có" --> STOCK
    STOCK -- "Không" --> ROLLBACK --> WORK
    STOCK -- "Có" --> CONSUME --> AMOUNT
    PARTS -- "Không" --> AMOUNT
    AMOUNT -- "Không" --> CORRECT --> WORK
    AMOUNT -- "Có" --> COMPLETE --> INVOICE --> PAY --> PAID
    PAID -- "Không / chưa xác nhận" --> UNPAID --> END
    PAID -- "Có" --> END
```

> Kiểm tra lại trạng thái từ `appointment_service.py` trước khi trình bày nhánh `CANCELLED`/từ chối báo giá. Luồng hoàn tất trong API hiện yêu cầu lịch `IN_PROGRESS`, không còn báo giá `PENDING`, và số tiền không vượt báo giá đã duyệt.

### Mermaid 07 — Sequence Diagram hoàn tất dịch vụ

```mermaid
sequenceDiagram
    actor Staff as Nhân viên
    participant UI as Flutter
    participant API as FastAPI
    participant DB as PostgreSQL
    participant Stock as Inventory service

    Staff->>UI: Nhập diagnosis, work, tổng tiền, phụ tùng
    UI->>API: POST /appointments/{id}/complete + JWT
    API->>DB: Đọc appointment và quyền cửa hàng
    DB-->>API: Lịch, trạng thái, quote
    API->>API: Kiểm tra IN_PROGRESS, quote không PENDING,<br/>tổng tiền không vượt báo giá đã duyệt
    API->>DB: Kiểm tra chưa có service log
    DB-->>API: Chưa có log
    API->>Stock: consume_service_parts(store_id, details)
    Stock->>DB: Kiểm tra và trừ tồn kho trong transaction
    alt Dữ liệu hợp lệ và đủ tồn kho
        Stock-->>API: Thành công
        API->>DB: Thêm services_log và service_details
        API->>DB: Cập nhật appointment = COMPLETED
        API->>DB: Commit transaction
        DB-->>API: Commit thành công
        API-->>UI: Trả invoice number, amount, issued_at
        UI-->>Staff: Hiển thị hoàn tất / hóa đơn
    else Không đủ hàng hoặc vi phạm điều kiện
        Stock-->>API: Lỗi nghiệp vụ
        API->>DB: Rollback transaction
        API-->>UI: Trả lỗi 409
        UI-->>Staff: Hiển thị lỗi để xử lý
    end
```

### Mermaid 08 — State Diagram trạng thái lịch

```mermaid
stateDiagram-v2
    [*] --> PENDING: Khách / admin tạo lịch
    PENDING --> IN_PROGRESS: Nhân viên cửa hàng cập nhật trạng thái
    PENDING --> CANCELLED: Hủy nếu service cho phép
    PENDING --> WAITING_FOR_APPROVAL: Nhân viên gửi báo giá
    IN_PROGRESS --> WAITING_FOR_APPROVAL: Nhân viên gửi báo giá
    WAITING_FOR_APPROVAL --> IN_PROGRESS: Khách duyệt / tiếp tục xử lý
    WAITING_FOR_APPROVAL --> CANCELLED: Khách từ chối nếu service cho phép
    IN_PROGRESS --> COMPLETED: Hoàn tất dịch vụ thành công
    COMPLETED --> [*]
    CANCELLED --> [*]
```

> Enum hiện có gồm `PENDING`, `IN_PROGRESS`, `WAITING_FOR_APPROVAL`, `COMPLETED`, `CANCELLED`. Service chuyển lịch từ `PENDING` sang `IN_PROGRESS` hoặc `CANCELLED`; đặt báo giá chuyển sang `WAITING_FOR_APPROVAL`; khách duyệt thì về `IN_PROGRESS`, từ chối thì sang `CANCELLED`; hoàn tất thành công thì sang `COMPLETED`. Các endpoint báo giá cần được đối chiếu riêng vì service hiện không giới hạn rõ trạng thái ban đầu.

### Mermaid 09 — Sequence Diagram thanh toán hóa đơn

```mermaid
sequenceDiagram
    actor Customer as Khách hàng
    participant UI as Flutter
    participant API as FastAPI
    participant DB as PostgreSQL
    participant Provider as SePay / webhook (nếu cấu hình)

    Customer->>UI: Mở hóa đơn của lịch đã hoàn tất
    UI->>API: GET payment theo appointment + JWT
    API->>DB: Kiểm tra chủ sở hữu và invoice
    DB-->>API: Hóa đơn và payment hiện tại
    API-->>UI: Trạng thái / mode / QR nếu khả dụng
    Customer->>UI: Chọn phương thức thanh toán
    UI->>API: POST payment method
    API->>DB: Tạo hoặc cập nhật payment
    alt Chế độ TEST
        API-->>UI: Trả thông tin TEST
        Note over UI,DB: Không diễn giải là giao dịch tiền thật
    else Thanh toán bên ngoài được cấu hình
        API-->>UI: Trả thông tin chuyển khoản / QR
        Provider->>API: Gửi webhook giao dịch
        API->>API: Xác minh chữ ký, số tiền và mã tham chiếu
        API->>DB: Cập nhật payment status và paid_at
        API-->>Provider: Kết quả webhook
    end
    UI->>API: GET payment để làm mới trạng thái
    API-->>UI: PENDING hoặc PAID
```

### Mermaid 10 — Flow quản lý dự án và cổng kiểm soát

```mermaid
flowchart LR
    KICKOFF["1. Khởi động<br/>rubric · charter · scope"]
    PLAN["2. Lập kế hoạch<br/>WBS · RACI · lịch · rủi ro"]
    ANALYZE["3. Phân tích<br/>actor · yêu cầu · acceptance"]
    DESIGN["4. Thiết kế<br/>sơ đồ · kiến trúc · ERD"]
    BUILD["5. Thực hiện / tích hợp<br/>Flutter · FastAPI · PostgreSQL"]
    VERIFY["6. Kiểm thử / kiểm soát chất lượng"]
    ACCEPT["7. Nghiệm thu<br/>đối chiếu rubric và bằng chứng"]
    HANDOVER["8. Bàn giao<br/>báo cáo · slide · hướng dẫn"]
    GATE1{"Phạm vi và yêu cầu<br/>được nhóm xác nhận?"}
    GATE2{"Thiết kế khớp<br/>mã nguồn/schema?"}
    GATE3{"Test đạt và lỗi<br/>được xử lý?"}
    REWORK["Tạo thẻ sửa đổi / cập nhật risk"]

    KICKOFF --> PLAN --> ANALYZE --> GATE1
    GATE1 -- "Chưa" --> REWORK --> ANALYZE
    GATE1 -- "Đạt" --> DESIGN --> GATE2
    GATE2 -- "Chưa" --> REWORK --> DESIGN
    GATE2 -- "Đạt" --> BUILD --> VERIFY --> GATE3
    GATE3 -- "Chưa" --> REWORK --> BUILD
    GATE3 -- "Đạt" --> ACCEPT --> HANDOVER
```

## 7. Chuẩn bị và bàn giao draw.io

Tạo một file gốc `EV-Care-DACN-Project.drawio` và các trang:

1. `01-Context`
2. `02-Use-Cases`
3. `03-WBS`
4. `04-Architecture`
5. `05-ERD`
6. `06-Service-Activity`
7. `07-Service-Sequence`
8. `08-Appointment-State`
9. `09-Payment-Sequence`
10. `10-PM-Gates`

Nếu rubric chỉ yêu cầu một số sơ đồ, ưu tiên theo rubric; các trang còn lại để phụ lục hoặc tài liệu nội bộ. Xuất PDF/PNG và lưu file `.drawio` có thể chỉnh sửa. Dưới mỗi sơ đồ trong báo cáo, ghi tên hình, mô tả ngắn, nguồn xác minh (`router`, model, schema hoặc test) và ngày cập nhật. Không đưa URL nội bộ, token, thông tin khách hàng hoặc ảnh có dữ liệu nhạy cảm vào bản nộp.

## 8. Checklist trước khi nộp

- [ ] Đã hỏi/đối chiếu rubric và deadline; ngày trong Trello không bị bịa.
- [ ] Tên nhóm, thành viên, stakeholder, người duyệt và RACI đã xác nhận.
- [ ] Project Charter, scope, mục tiêu, WBS, lịch, rủi ro, giao tiếp, chất lượng có đủ theo rubric.
- [ ] Các thẻ Trello có owner, phụ thuộc, tiêu chí nghiệm thu, bằng chứng; `Done` không phải trạng thái ước lượng.
- [ ] Phân biệt chức năng DACN kế thừa, chức năng nhóm sửa và chức năng nhóm mới làm.
- [ ] Use case phản ánh đúng quyền thật; ERD phản ánh FK/unique thật; trạng thái phản ánh service thật.
- [ ] Mermaid được chèn vào draw.io, căn chỉnh và kiểm tra lại sau khi render.
- [ ] Test được chạy lại trên commit bàn giao; số liệu báo cáo khớp output thực.
- [ ] E2E dùng test data; tồn kho test đã được khôi phục; không để dữ liệu thử trên DB thật.
- [ ] Báo cáo nêu rõ hạn chế/chưa xác minh: ví dụ thanh toán live, phụ tùng E2E, notification nền hoặc production nếu không kiểm chứng.
- [ ] Không có mật khẩu, token, secret, email/điện thoại khách thật hoặc bản dump dữ liệu thật trong bảng/tài liệu/screenshot.

**Lưu ý:** Không có bộ mẫu nào đảm bảo “không thiếu gì” khi chưa xem rubric chính thức của giảng viên. Tài liệu này bao quát bộ hồ sơ quản lý dự án phần mềm và các sơ đồ kỹ thuật hợp lý cho DACN; dùng checklist mục 8 để đối chiếu rubric trước khi nộp.

## 9. Checklist bằng chứng cho các thẻ đang có trên bảng Trello

Ảnh bảng hiện tại cho thấy sáu nhóm giai đoạn và các thẻ 1.1.1–1.6.3. Dấu tròn xanh có dấu tích nghĩa là thẻ đang được **đánh dấu hoàn thành trong Trello**; Trello không xác minh rằng đầu ra hay bằng chứng thật sự tồn tại. Trước khi giữ dấu xanh, mở từng thẻ, đối chiếu checklist bên dưới và đính kèm bằng chứng thật. Nếu chưa làm/chưa có bằng chứng, bỏ dấu hoàn thành hoặc chuyển về trạng thái phù hợp.

**Lưu ý thấy trong ảnh:** thẻ `1.3.1 Phát triển giao diện Flutter` có dấu xanh nhưng chỉ báo checklist `0/3`. Đây là trạng thái mâu thuẫn; cần hoàn thành checklist và đính kèm bằng chứng trước, hoặc bỏ dấu xanh. Không tick checklist thay cho việc thực hiện công việc.

### Cách thêm vào từng thẻ

1. Mở thẻ → **Checklist** → tạo checklist tên `Bằng chứng nghiệm thu`.
2. Thêm các mục tương ứng bên dưới; mục nào chưa có thì để chưa tick.
3. Dùng **Attachment** để tải ảnh/PDF/log đã che thông tin nhạy cảm, hoặc dán liên kết tài liệu/commit/test report có quyền truy cập cho người chấm.
4. Không dùng comment “đã làm” làm bằng chứng duy nhất. Tên file/đường dẫn phải mở được; ảnh phải thấy màn hình/kết quả cần chứng minh.
5. Chỉ giữ dấu xanh khi toàn bộ tiêu chí nghiệm thu của thẻ đạt và bằng chứng đã đính kèm.

### Thẻ 1.1 — Khảo sát và phân tích

#### 1.1.1 Xác định đối tượng sử dụng

- [ ] Đính kèm bảng actor: `user`, `staff`, `store_manager`, `admin`; mỗi vai trò có mục tiêu và chức năng được phép.
- [ ] Đính kèm sơ đồ Use Case đã đối chiếu API/UI.
- [ ] Đính kèm biên bản hoặc comment xác nhận của nhóm.
- [ ] Bằng chứng kỹ thuật có thể dẫn: `DACN/backend/app/models/user_role.py`, `DACN/backend/app/api/dependencies.py`, ảnh giao diện đã che tên/email thật.
- **Đạt khi:** đủ bốn vai trò; quyền không bị suy đoán; nhóm xác nhận nội dung.

#### 1.1.2 Thu thập yêu cầu chức năng

- [ ] Đính kèm danh sách yêu cầu có mã, actor, mô tả, điều kiện trước/sau và tiêu chí nghiệm thu.
- [ ] Đính kèm bảng truy vết yêu cầu → màn hình Flutter → API → bảng dữ liệu → test.
- [ ] Đính kèm nguồn xác minh cho từng chức năng, ví dụ router/model/test; ghi rõ chức năng kế thừa hay nhóm thực sự thay đổi.
- [ ] Đính kèm biên bản nhóm/giảng viên chốt phạm vi.
- **Đạt khi:** mỗi yêu cầu có cách kiểm tra và không tuyên bố chức năng chưa kiểm chứng.

#### 1.1.3 Xác định yêu cầu phi chức năng

- [ ] Đính kèm danh sách yêu cầu về bảo mật, khả dụng, hiệu năng, tương thích, sao lưu/khôi phục và khả năng sử dụng nếu rubric yêu cầu.
- [ ] Với yêu cầu đo lường được, đính kèm phương pháp, môi trường, dữ liệu đo và kết quả thật.
- [ ] Nếu chưa đo, ghi `chưa kiểm chứng`/`ngoài phạm vi`; không ghi các con số tự đặt như kết quả.
- [ ] Đính kèm xác nhận phạm vi phi chức năng của nhóm/giảng viên.
- **Đạt khi:** phân biệt rõ yêu cầu, phương pháp kiểm thử và kết quả đã đo.

### Thẻ 1.2 — Thiết kế hệ thống

#### 1.2.1 Thiết kế kiến trúc hệ thống

- [ ] Đính kèm sơ đồ Mermaid kiến trúc đã render trong draw.io và file `.drawio` gốc.
- [ ] Đính kèm chú giải luồng Flutter → FastAPI → PostgreSQL; chỉ thể hiện tích hợp ngoài (email, bản đồ, thanh toán) nếu kiểm tra cấu hình.
- [ ] Đính kèm nguồn xác minh: `DACN/backend/main.py`, API routers, cấu hình API client Flutter; che URL nội bộ/secret.
- [ ] Đính kèm review của thành viên khác.
- **Đạt khi:** sơ đồ đúng với mã nguồn và không mô tả thành phần chưa triển khai như đang hoạt động.

#### 1.2.2 Thiết kế cơ sở dữ liệu

- [ ] Đính kèm ERD `.drawio` và ảnh/PDF render.
- [ ] Đính kèm schema nguồn `DACN/backup.sql` và danh sách model được đối chiếu.
- [ ] Đánh dấu PK/FK/unique và các quan hệ do ứng dụng kiểm soát thay vì ràng buộc DB.
- [ ] Đính kèm kết quả kiểm tra migration trên database thử; không đưa dump chứa dữ liệu thật.
- **Đạt khi:** bảng/cột/quan hệ khớp schema bàn giao; migration đã được kiểm tra an toàn.

#### 1.2.3 Thiết kế giao diện ứng dụng

- [ ] Đính kèm bản mockup/prototype hoặc ảnh màn hình thực tế theo từng vai trò.
- [ ] Đính kèm ánh xạ màn hình → use case/yêu cầu.
- [ ] Đính kèm ghi nhận review usability/feedback và chỉnh sửa nếu có.
- [ ] Che email, số điện thoại, token, dữ liệu khách hàng trong ảnh.
- **Đạt khi:** các luồng chính có màn hình tương ứng và ảnh đúng phiên bản bàn giao.

### Thẻ 1.3 — Phát triển ứng dụng

#### 1.3.1 Phát triển giao diện Flutter

- [ ] Đính kèm link commit/PR chứa các thay đổi giao diện thuộc phạm vi nhóm.
- [ ] Đính kèm ảnh/video ngắn các màn hình và luồng theo vai trò trên bản build đúng commit.
- [ ] Đính kèm output `flutter test` và `flutter analyze` của đúng nhánh/commit; ghi rõ lỗi tồn tại nếu có.
- [ ] Đính kèm checklist `0/3` đã hoàn thành bằng kết quả thật; không chỉ tick cho đủ.
- **Đạt khi:** giao diện hoạt động theo tiêu chí, test được lưu, lỗi đã biết được ghi nhận.

#### 1.3.2 Phát triển backend

- [ ] Đính kèm link commit/PR và danh sách route/service/schema thuộc phạm vi.
- [ ] Đính kèm kết quả test backend và test API theo vai trò trên đúng commit.
- [ ] Đính kèm ví dụ request/response đã xóa token và dữ liệu cá nhân.
- [ ] Đính kèm danh sách lỗi đã sửa hoặc giới hạn còn tồn tại.
- **Đạt khi:** endpoint trong phạm vi có test hoặc bằng chứng thực thi phù hợp; lỗi/giới hạn được công khai.

#### 1.3.3 Tích hợp CSDL và lưu trữ ảnh

- [ ] Đính kèm sơ đồ/ghi nhận luồng Flutter → API → PostgreSQL và API → lưu trữ ảnh.
- [ ] Đính kèm kết quả migration/CRUD trên database thử, gồm tình huống lỗi và cleanup.
- [ ] Đính kèm ảnh minh chứng sửa chữa dùng dữ liệu thử cùng metadata API; không dùng ảnh khách thật.
- [ ] Đính kèm xác nhận tệp được lưu/xóa theo cấu hình; không đính kèm nội dung secret.
- **Đạt khi:** tích hợp được xác minh trên môi trường thử và không để dữ liệu thử/tệp mồ côi.

### Thẻ 1.4 — Kiểm thử và đảm bảo chất lượng

#### 1.4.1 Kiểm thử chức năng

- [ ] Đính kèm test plan/case: mã case, tiền điều kiện, bước chạy, expected, actual, pass/fail.
- [ ] Đính kèm output test tự động và ảnh cho các kiểm thử thủ công.
- [ ] Bao phủ luồng chính và lỗi/biên; ghi rõ thiết bị, môi trường và commit.
- **Đạt khi:** mỗi chức năng trong phạm vi có kết quả kiểm tra và bug fail đã được theo dõi.

#### 1.4.2 Kiểm thử API và cơ sở dữ liệu

- [ ] Đính kèm test report endpoint gồm thành công, xác thực, phân quyền và dữ liệu không hợp lệ.
- [ ] Đính kèm query/kiểm tra schema đã loại email, tên, số điện thoại, token và dữ liệu thật.
- [ ] Đính kèm bằng chứng transaction/migration/rollback trong database thử.
- [ ] Không chụp màn hình có Authorization header hoặc secret.
- **Đạt khi:** API và lưu trữ dữ liệu đáp ứng tiêu chí; quyền theo vai trò được kiểm tra.

#### 1.4.3 Kiểm thử tích hợp ứng dụng

- [ ] Đính kèm video/ảnh luồng Flutter → API → database trên test environment.
- [ ] Đính kèm backend/frontend test outputs khớp commit và môi trường.
- [ ] Ghi bước cleanup và xác nhận dữ liệu/tồn kho thử đã khôi phục.
- [ ] Ghi riêng phần chưa thử (ví dụ phụ tùng tồn kho hoặc thanh toán live).
- **Đạt khi:** luồng E2E tái hiện được; không gọi môi trường hoặc giao dịch thật ngoài kế hoạch.

### Thẻ 1.5 — Triển khai hệ thống

#### 1.5.1 Đóng gói ứng dụng và backend

- [ ] Đính kèm lệnh build và log build không có secret.
- [ ] Đính kèm tên/phiên bản artifact, commit nguồn, nền tảng build và checksum nếu nhóm dùng.
- [ ] Đính kèm bằng chứng khởi chạy artifact trong môi trường thử; không gọi build local là production deployment.
- **Đạt khi:** artifact mở/chạy được trên nền tảng mục tiêu đã chốt và khớp commit.

#### 1.5.2 Cấu hình môi trường triển khai

- [ ] Đính kèm sơ đồ môi trường dev/test/demo và danh sách **tên biến** cần cấu hình, không ghi giá trị bí mật.
- [ ] Đính kèm ảnh/log health check đã che host, token, thông tin kết nối nhạy cảm.
- [ ] Đính kèm kiểm tra cấu hình Flutter API base URL khớp môi trường demo.
- **Đạt khi:** môi trường được dựng lại bằng hướng dẫn; secret được lưu ngoài tài liệu/bảng Trello.

#### 1.5.3 Triển khai và kiểm tra vận hành

- [ ] Đính kèm biên bản triển khai xác định rõ môi trường local/test/demo/production.
- [ ] Đính kèm smoke-test: đăng nhập thử, gọi chức năng chính, database health và kiểm tra log.
- [ ] Đính kèm ảnh/video demo đã che dữ liệu; ghi lỗi hoặc downtime nếu có.
- [ ] Nếu chưa có môi trường hosted, ghi `chạy demo local`, không tạo URL production giả.
- **Đạt khi:** môi trường được nêu đúng thực tế và smoke-test đạt theo tiêu chí đã thống nhất.

### Thẻ 1.6 — Tài liệu và bàn giao

#### 1.6.1 Tài liệu hướng dẫn sử dụng

- [ ] Đính kèm tài liệu PDF/Doc phiên bản bàn giao.
- [ ] Bao phủ thao tác theo vai trò, lỗi thường gặp, luồng dịch vụ và giới hạn đã biết.
- [ ] Đính kèm ảnh giao diện mới, không chứa thông tin người dùng thật.
- **Đạt khi:** người dùng thử có thể làm theo hướng dẫn mà không cần hỏi tác giả ở từng bước.

#### 1.6.2 Tài liệu cài đặt và vận hành

- [ ] Đính kèm README/hướng dẫn cài dependency, cấu hình biến môi trường dạng placeholder, migrate và chạy backend/frontend.
- [ ] Đính kèm kết quả một thành viên khác làm theo tài liệu trên máy/môi trường sạch.
- [ ] Đính kèm hướng dẫn backup/restore test DB và xử lý lỗi cơ bản nếu rubric yêu cầu.
- [ ] Xác nhận không chứa `.env`, mật khẩu, JWT secret, API key hoặc dump database thật.
- **Đạt khi:** người khác dựng được môi trường demo từ tài liệu mà không cần bí mật của tác giả.

#### 1.6.3 Bàn giao sản phẩm

- [ ] Đính kèm checklist bàn giao: source/commit, `.drawio`, báo cáo, hướng dẫn, test report, artifact demo.
- [ ] Đính kèm biên bản/ghi nhận nghiệm thu và danh sách hạn chế còn mở.
- [ ] Đính kèm xác nhận quyền truy cập tài liệu cho người nhận; không công khai dữ liệu riêng tư.
- **Đạt khi:** đủ deliverables theo rubric, người nhận truy cập được, và trạng thái hoàn thành khớp bằng chứng.

### Bằng chứng hiện có đã biết — chỉ dùng khi còn tồn tại và mở kiểm tra được

- Mã nguồn DACN: thư mục `DACN/frontend`, `DACN/backend`.
- Schema tham chiếu: `DACN/backup.sql`.
- Tài liệu sơ đồ Mermaid có trước: `DACN/SO_DO_MERMAID_DRAWIO.md`.
- Kết quả kiểm thử trước đây trong lịch sử dự án: backend 72 test; Flutter 5 test. **Chạy lại để lấy output hiện tại** trước khi gắn vào Trello/báo cáo.
- Luồng service E2E trước đây đạt 10 assertions cho mỗi backend, nhưng các con số này không phải bằng chứng đính kèm tự động và E2E dùng phụ tùng tồn kho chưa được xác minh.

Danh sách trên mô tả **bằng chứng cần thu thập**, không có nghĩa các tệp/ảnh/log đó đã được tạo hoặc đính kèm. Chỉ tick từng mục sau khi đã đưa đúng artifact thật vào thẻ Trello.

## 10. Prompt Gemini tạo bảng tính Gantt

Lịch dưới đây theo hai hình tham khảo: **27 ngày làm việc**, chưa gắn ngày lịch hay thành viên. Nhóm xác nhận lại trước khi dùng làm lịch chính thức.

| ID | Công việc | Tiền nhiệm | Thời lượng | Ngày tương đối |
|---|---|---|---:|---|
| A | Phân tích yêu cầu và phân quyền | — | 3 | N1–N3 |
| B | Thiết kế kiến trúc và ERD | A | 3 | N4–N6 |
| C | Thiết kế UI Flutter cho 4 vai trò | A | 3 | N4–N6 |
| D | Auth OTP, xe và cửa hàng | B | 4 | N7–N10 |
| E | API đặt lịch, báo giá và kho | D | 6 | N11–N16 |
| F | SePay webhook và ảnh minh chứng | E | 4 | N17–N20 |
| G | Code Flutter và bản đồ OSM | C | 8 | N7–N14 |
| H | Tích hợp và kiểm thử E2E | F, G | 5 | N21–N25 |
| I | Đóng gói demo và báo cáo | H | 2 | N26–N27 |

**Đường găng:** A-B-D-E-F-H-I = 27 ngày. **Đường phụ:** A-C-G-H-I = 21 ngày; dự trữ 6 ngày.

```text
Tạo file Excel có thể tải xuống tên EV-Care-DACN-Gantt-PERT.xlsx, tương thích Excel và Google Sheets, bằng tiếng Việt cho dự án DACN EV Care (Flutter, FastAPI, PostgreSQL). Tạo các sheet Gantt, PERT và HuongDan. Dùng chính xác các công việc, tiền nhiệm, thời lượng và ngày tương đối N1–N27 trong bảng dữ liệu phía trên; ngày tính theo ngày làm việc, công việc C và G chạy song song với nhánh backend. Tạo Gantt dạng bảng có thanh màu cho từng ngày N1–N27, predecessor, thời lượng, start/finish, owner để nhóm điền, trạng thái và % hoàn thành. Tô đỏ đường găng A-B-D-E-F-H-I, xanh nhánh phụ A-C-G-H-I; H chỉ bắt đầu khi cả F và G xong. Sheet PERT có network diagram, ES/EF/LS/LF, float; tổng đường găng phải ra đúng 27 ngày, nhánh phụ 21 ngày, slack 6 ngày. Để trống ngày bắt đầu lịch và owner, không bịa người, ngày thực hay tiến độ. Ghi rõ đây là kế hoạch ước lượng mẫu cần nhóm xác nhận. Không dùng macro; kiểm tra không có lỗi công thức.
```
