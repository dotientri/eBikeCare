# BẢN THẢO BÁO CÁO EV CARE

> Bản thảo dưới đây được đối chiếu với mã nguồn và kết quả kiểm thử hiện tại. Các dòng `〔CHÈN HÌNH ...〕` là vị trí chèn ảnh, không phải hình đã có. Trước khi nộp, thay các dòng này bằng ảnh chụp thật của ứng dụng hoặc sơ đồ do nhóm tự vẽ. Không đưa mật khẩu, token, `.env`, khóa HMAC hay thông tin tài khoản thật vào ảnh.

## DANH MỤC BẢNG BIỂU

> Tên Bảng 1–7 được đặt theo nội dung các bảng trong bản thảo/ảnh tài liệu đã cung cấp. Điền số trang sau khi hoàn tất dàn trang trong Word.

| Số hiệu | Tên bảng | Trang |
|---|---|---:|
| Bảng 1 | Tiêu chí tra cứu trung tâm bảo dưỡng | … |
| Bảng 2 | Yêu cầu chức năng của hệ thống theo tác nhân (phần 1) | … |
| Bảng 3 | Yêu cầu chức năng và tiêu chí nghiệm thu theo tác nhân (phần 2) | … |
| Bảng 4 | Yêu cầu phi chức năng của hệ thống | … |
| Bảng 5 | Môi trường triển khai và cấu hình hệ thống | … |
| Bảng 6 | Các kịch bản kiểm thử chức năng xe, lịch nhắc và đặt lịch | … |
| Bảng 7 | Các kịch bản kiểm thử bản đồ và thông báo | … |

## DANH MỤC HÌNH ẢNH

> Điền số trang sau khi thay các dòng `〔CHÈN HÌNH ...〕` bằng hình và hoàn tất dàn trang.

| Số hiệu | Tên hình | Trang |
|---|---|---:|
| Hình 2.4.1 | Giao diện Trang chủ dành cho khách hàng | … |
| Hình 2.4.2 | Hồ sơ xe và danh sách lịch nhắc bảo dưỡng | … |
| Hình 2.4.3 | Biểu mẫu đặt lịch và lựa chọn thời gian bảo dưỡng | … |
| Hình 2.4.4 | Bản đồ trung tâm dịch vụ tại TP. Hồ Chí Minh | … |
| Hình 2.4.5 | Bộ lọc và thông tin chi tiết trung tâm dịch vụ | … |
| Hình 3.1 | Kiến trúc triển khai và các dịch vụ tích hợp | … |
| Hình 3.2 | Hồ sơ xe và lịch sử dịch vụ liên quan | … |
| Hình 3.3 | Quy trình xác định và hiển thị lịch nhắc đến hạn | … |
| Hình 3.4 | Kết quả hiển thị và tra cứu trung tâm trên bản đồ | … |
| Hình 3.5 | Kết quả chạy kiểm thử backend và giao diện Flutter | … |

## DANH MỤC CÁC TỪ VIẾT TẮT

| Từ viết tắt | Tên tiếng Anh | Giải nghĩa |
|---|---|---|
| AI | Artificial Intelligence | Trí tuệ nhân tạo |
| API | Application Programming Interface | Giao diện lập trình ứng dụng |
| CSDL | — | Cơ sở dữ liệu |
| ERD | Entity–Relationship Diagram | Sơ đồ thực thể – liên kết |
| EV | Electric Vehicle | Xe điện |
| GPS | Global Positioning System | Hệ thống định vị toàn cầu |
| HMAC | Hash-based Message Authentication Code | Mã xác thực thông điệp dựa trên hàm băm |
| HOT | Humanitarian OpenStreetMap Team | Nhóm Humanitarian OpenStreetMap; tên lớp tile bản đồ được dùng trong ứng dụng |
| HTTP | Hypertext Transfer Protocol | Giao thức truyền tải siêu văn bản |
| HTTPS | Hypertext Transfer Protocol Secure | HTTP được bảo vệ bằng mã hóa TLS |
| JSON | JavaScript Object Notation | Định dạng trao đổi dữ liệu dạng đối tượng |
| JWT | JSON Web Token | Chuẩn token dùng cho xác thực/ủy quyền |
| NFR | Non-Functional Requirement | Yêu cầu phi chức năng |
| OSM | OpenStreetMap | Dự án bản đồ cộng đồng OpenStreetMap |
| QR | Quick Response | Mã phản hồi nhanh; mã ma trận dùng để quét |
| REST | Representational State Transfer | Kiểu kiến trúc trao đổi dữ liệu qua HTTP |
| R | Requirement | Mã yêu cầu chức năng trong bảng yêu cầu |
| SMS | Short Message Service | Dịch vụ tin nhắn ngắn |
| TC | Test Case | Kịch bản kiểm thử |
| UI | User Interface | Giao diện người dùng |
| UX | User Experience | Trải nghiệm người dùng |
| VND | Vietnamese đồng | Đồng Việt Nam |

## 2.4. Thiết kế giao diện (UI/UX Mockup cho các màn hình chính: Trang chủ, Lịch bảo dưỡng, Bản đồ trung tâm)

### 2.4.1. Mục tiêu thiết kế

Giao diện EV Care được xây dựng theo hướng ưu tiên thao tác trên điện thoại, chữ và nút bấm dễ nhận biết, đồng thời vẫn có thể sử dụng trên trình duyệt web. Các nhóm chức năng được tổ chức theo vai trò: khách hàng tập trung vào xe, lịch bảo dưỡng, trung tâm dịch vụ và phụ tùng; nhân viên cửa hàng tập trung vào lịch hẹn và vận hành; quản lý cửa hàng tập trung vào cửa hàng được giao; quản trị viên theo dõi phạm vi toàn hệ thống.

Thanh điều hướng của khách hàng gồm các khu vực Tổng quan, Xe của tôi, Lịch hẹn, Trung tâm dịch vụ và Phụ tùng. Các thao tác thường dùng như đặt lịch, thêm xe, cập nhật số km, xem lịch sử dịch vụ và tìm đường đến trung tâm được đặt trong ngữ cảnh tương ứng để giảm số bước thao tác. Màu sắc, biểu tượng và nhãn trạng thái được dùng nhất quán; các hộp thoại ngày giờ và bộ lọc có thể cuộn trên màn hình nhỏ.

### 2.4.2. Màn hình Trang chủ

Trang chủ dành cho khách hàng mở đầu bằng lời chào theo tên tài khoản và thẻ giới thiệu EV Care. Tại thanh điều hướng phía dưới, người dùng có thể chuyển trực tiếp đến hồ sơ xe, lịch hẹn, danh bạ trung tâm và phụ tùng. Menu tài khoản chứa các thao tác hồ sơ, cài đặt, hỗ trợ, chuyển tài khoản đã lưu và đăng xuất.

Đối với các vai trò nội bộ, nội dung tổng quan thay đổi theo quyền: quản trị viên thấy các lối vào quản lý người dùng, cửa hàng và phụ tùng; quản lý cửa hàng thấy lịch và tồn kho trong phạm vi cửa hàng được gán; nhân viên thấy các thao tác phục vụ lịch sửa chữa. Cách phân tách này giúp người dùng nhận biết ngay phạm vi công việc của mình thay vì phải đi qua cùng một màn hình quản trị.

〔CHÈN HÌNH 2.4.1: Ảnh chụp Trang chủ EV Care trên tài khoản khách hàng, có lời chào, thẻ giới thiệu và thanh điều hướng. Nên chụp ở kích thước điện thoại; không dùng ảnh tài khoản quản trị để thay cho giao diện khách hàng.〕

**Hình 2.4.1.** Giao diện Trang chủ dành cho khách hàng.

### 2.4.3. Màn hình Lịch bảo dưỡng và hồ sơ xe

Trong khu vực Xe của tôi, khách hàng có thể đăng ký xe điện bằng thông tin như số khung, hãng, dòng xe, tình trạng pin, ngày mua, thời hạn bảo hành và số kilomet hiện tại. Mỗi xe được trình bày thành một thẻ có thể mở rộng. Khi mở thẻ, người dùng xem các mốc bảo hành, lịch nhắc bảo dưỡng, lịch sử dịch vụ, cập nhật số kilomet hoặc tạo thêm lịch nhắc.

Lịch nhắc do người dùng tạo gắn với một xe cụ thể. Mỗi lịch có tên công việc và ít nhất một điều kiện đến hạn: ngày thực hiện hoặc số kilomet. Khi điều kiện ngày đã đến/quá hạn hoặc số kilomet hiện tại đạt ngưỡng đã đặt, ứng dụng hiển thị trạng thái “Đến hạn”; người dùng có thể đánh dấu lịch nhắc đã hoàn thành. Nếu lịch chưa đến hạn, giao diện hiển thị trạng thái lịch dự kiến.

Việc đặt lịch dịch vụ được thực hiện ở màn hình Lịch hẹn. Người dùng chọn xe, cửa hàng, loại dịch vụ, ngày và giờ; có thể nhập số kilomet và ghi chú. Ngày và giờ được chọn bằng bộ chọn lịch/giờ của ứng dụng. Sau khi gửi, lịch hẹn được lưu với trạng thái khởi tạo và người dùng có thể mở lịch để xem tiến độ, báo giá hoặc hóa đơn theo trạng thái nghiệp vụ.

〔CHÈN HÌNH 2.4.2: Ảnh chụp thẻ một xe đã mở rộng, nhìn thấy số khung hoặc dòng xe, số kilomet, danh sách nhắc lịch và nút “Thêm nhắc lịch”. Có thể ghép ảnh thứ hai của hộp thoại chọn ngày/km nếu ảnh đầu không đủ rõ.〕

**Hình 2.4.2.** Hồ sơ xe và danh sách lịch nhắc bảo dưỡng.

〔CHÈN HÌNH 2.4.3: Ảnh chụp biểu mẫu đặt lịch, thể hiện xe, cửa hàng và bộ chọn ngày/giờ. Nếu không thể gộp rõ trong một ảnh, dùng hai ảnh con (a) biểu mẫu và (b) hộp thoại chọn ngày hoặc giờ.〕

**Hình 2.4.3.** Biểu mẫu đặt lịch và lựa chọn thời gian bảo dưỡng.

### 2.4.4. Màn hình Bản đồ trung tâm dịch vụ

Màn hình Trung tâm dịch vụ khởi tạo bản đồ tại khu vực Thành phố Hồ Chí Minh. Các cửa hàng đang hoạt động có thông tin tọa độ được biểu diễn bằng ghim. Phía trên bản đồ có ô tìm kiếm theo hãng, tên trung tâm, đường hoặc khu vực; bộ lọc cho phép thu hẹp theo hãng, khu vực và chỉ giữ các điểm có ghim. Người dùng có thể chuyển qua lại giữa bản đồ và danh sách để chọn trung tâm phù hợp.

Khi chọn một ghim hoặc một mục trong danh sách, giao diện mở chi tiết trung tâm, gồm tên, hãng, địa chỉ, số điện thoại nếu có và độ chính xác của tọa độ. Người dùng có thể gọi điện để xác nhận dịch vụ hoặc mở địa chỉ trên Google Maps. Những địa điểm không có tọa độ phù hợp vẫn có thể được xem trong danh sách và mở bằng liên kết tìm kiếm địa chỉ.

Bản đồ ứng dụng hiện sử dụng thư viện Flutter Map cùng lớp bản đồ OpenStreetMap HOT. Đây là bản đồ nền và ghim địa điểm; chức năng chỉ đường được chuyển sang Google Maps bằng liên kết ngoài. Phiên bản hiện tại chưa tính khoảng cách từ vị trí GPS của khách hàng, chưa xếp hạng cửa hàng theo khoảng cách và chưa dựng tuyến đường/đường đi ngay trong ứng dụng.

〔CHÈN HÌNH 2.4.4: Ảnh chụp màn hình bản đồ ở TP. Hồ Chí Minh có các ghim cửa hàng và bộ đếm điểm/ghim. Cần kiểm tra bản đồ tải thành công trước khi chụp.〕

**Hình 2.4.4.** Bản đồ trung tâm dịch vụ tại TP. Hồ Chí Minh.

〔CHÈN HÌNH 2.4.5: Ảnh chụp bộ lọc theo hãng/khu vực hoặc màn hình chi tiết một trung tâm có địa chỉ và nút mở Google Maps.〕

**Hình 2.4.5.** Bộ lọc và thông tin chi tiết trung tâm dịch vụ.

---

# CHƯƠNG 3. CÀI ĐẶT THỬ NGHIỆM, KẾT QUẢ VÀ ĐÁNH GIÁ

## 3.1. Môi trường triển khai và cấu hình hệ thống

### 3.1.1. Môi trường phát triển và thử nghiệm

Hệ thống được xây dựng và chạy thử theo mô hình ứng dụng Flutter giao tiếp với máy chủ API FastAPI. Máy khách gửi/nhận dữ liệu JSON qua REST API; PostgreSQL lưu thông tin tài khoản, xe, cửa hàng, lịch hẹn và lịch nhắc. Thông tin xác thực API được xử lý bằng JWT. Bản đồ được hiển thị ở giao diện Flutter bằng Flutter Map và lớp bản đồ OpenStreetMap HOT.

**Bảng 5.** Môi trường triển khai và cấu hình hệ thống.

| Thành phần | Cấu hình/môi trường ghi nhận |
|---|---|
| Hệ điều hành phát triển | Windows |
| Ứng dụng giao diện | Flutter 3.47.8, Dart 3.13.7 |
| Máy chủ API | Python 3.13.17, FastAPI |
| Cơ sở dữ liệu | PostgreSQL 15.19 |
| Giao tiếp | REST API, JSON, HTTP/HTTPS |
| Bản đồ | `flutter_map` 8.2.2, `latlong2` 0.9.1, tile OpenStreetMap HOT |
| Thiết bị kiểm tra | Trình duyệt web và Android Emulator |
| Chế độ thanh toán khi thử | SePay Test mode; cấu hình ứng dụng `PAYMENT_TEST_MODE=true` |

Phiên bản thư viện trên được ghi nhận tại môi trường chạy thử; khi trình bày kết quả cần chụp lệnh phiên bản hoặc đối chiếu lại thiết bị dùng để bảo vệ đồ án nếu môi trường đã thay đổi.

### 3.1.2. Cấu hình chạy thử

Trong môi trường phát triển, backend đọc thông tin kết nối cơ sở dữ liệu, khóa JWT và cấu hình tích hợp từ biến môi trường của máy chủ. Các khóa và mật khẩu không được đưa vào mã nguồn hoặc báo cáo. Giao diện Flutter gọi API thông qua địa chỉ backend cấu hình cho môi trường tương ứng. Bản web và ứng dụng Android có thể chạy với cùng backend nhưng phải dùng địa chỉ API mà thiết bị truy cập được.

Để thử webhook từ một dịch vụ bên ngoài trên máy phát triển, cần có HTTPS tunnel trỏ đến cổng backend. URL tunnel miễn phí có thể thay đổi khi khởi tạo lại; vì vậy phải cập nhật URL trong cấu hình webhook SePay sau mỗi lần URL thay đổi. SePay Test mode được dùng để mô phỏng giao dịch, không phải thanh toán tiền thật. Khi trình bày, không chụp màn hình có token, khóa HMAC, mật khẩu, thông tin đăng nhập hoặc nội dung `.env`.

〔CHÈN HÌNH 3.1: Sơ đồ kiến trúc do nhóm tự vẽ: Flutter Android/Web → REST API FastAPI → PostgreSQL; nhánh bản đồ Flutter → OpenStreetMap HOT; nhánh mở chỉ đường → Google Maps; nhánh webhook thử nghiệm SePay → HTTPS tunnel → API. Vẽ rõ đâu là thành phần chạy trong ứng dụng và đâu là dịch vụ ngoài.〕

**Hình 3.1.** Kiến trúc triển khai và các dịch vụ tích hợp.

## 3.2. Triển khai các chức năng cốt lõi

### 3.2.1. Quản lý thông tin xe và lịch sử bảo dưỡng

Khách hàng đăng ký xe gắn với tài khoản đang đăng nhập. Dữ liệu xe gồm số khung, hãng, dòng xe, tình trạng pin, số kilomet, ngày mua và ngày hết hạn bảo hành. Số khung trùng bị từ chối nhằm tránh tạo nhiều hồ sơ cho cùng một xe. Chủ xe có thể cập nhật số kilomet; tầng nghiệp vụ không cho phép kilomet mới nhỏ hơn kilomet đã lưu.

Lịch sử bảo dưỡng được truy vấn theo xe thông qua các lịch hẹn liên quan. Mỗi lần xem lịch sử, giao diện hiển thị loại dịch vụ, thời gian hẹn và trạng thái. Các trạng thái nghiệp vụ được sử dụng gồm chờ xác nhận (`PENDING`), đang sửa chữa (`IN_PROGRESS`), chờ khách duyệt báo giá (`WAITING_FOR_APPROVAL`), hoàn tất (`COMPLETED`) và đã hủy (`CANCELLED`). Các thao tác thay đổi trạng thái phải tuân theo vai trò và quy trình của lịch hẹn.

Luồng tổng quát:

1. Khách hàng đăng ký xe và hệ thống kiểm tra dữ liệu, quyền sở hữu và tính duy nhất của số khung.
2. Khách hàng chọn xe khi tạo lịch hẹn bảo dưỡng; lịch hẹn liên kết xe, cửa hàng, thời gian và loại dịch vụ.
3. Nhân viên/cửa hàng cập nhật trạng thái theo quy trình được phân quyền.
4. Lịch sử được truy vấn từ các lịch hẹn của xe và hiển thị trong hồ sơ xe.
5. Khách hàng cập nhật số kilomet để làm căn cứ theo dõi các lịch nhắc dựa trên quãng đường.

〔CHÈN HÌNH 3.2: Ảnh chụp một hồ sơ xe có lịch sử bảo dưỡng, tối thiểu thấy loại dịch vụ, ngày hẹn và trạng thái. Nếu dữ liệu thử nghiệm có thông tin cá nhân, che tên, email và số khung trước khi đưa vào báo cáo.〕

**Hình 3.2.** Hồ sơ xe và lịch sử dịch vụ liên quan.

### 3.2.2. Tính toán điều kiện đến hạn và nhắc bảo dưỡng

Mỗi nhắc lịch được lưu với chủ sở hữu, xe, tiêu đề, ngày đến hạn (nếu có), kilomet đến hạn (nếu có) và cờ hoàn thành. Hệ thống yêu cầu người tạo đặt ít nhất một trong hai điều kiện: ngày hoặc kilomet. Người dùng có thể đặt đồng thời cả hai điều kiện.

Quy tắc xác định nhắc lịch đến hạn trong giao diện:

```text
Nếu lịch đã hoàn thành:
    Không hiển thị là đến hạn.
Ngược lại:
    Đến hạn = (có ngày hẹn và ngày hẹn <= ngày hiện tại)
              HOẶC (có mốc km và km hiện tại >= mốc km)
```

Do đó, chỉ cần một trong hai điều kiện đạt ngưỡng là lịch được đánh dấu đến hạn. Lịch đã hoàn thành không tiếp tục được tính là lịch đang đến hạn. Sau khi khách hàng cập nhật kilomet hoặc làm mới hồ sơ, trạng thái được tính lại từ ngày hiện tại, số kilomet và dữ liệu nhắc đã lưu.

**Giới hạn cần nêu chính xác:** phiên bản hiện tại lưu và hiển thị nhắc lịch trong hồ sơ xe, nhưng chưa có bộ lập lịch chạy nền để tự gửi push notification, SMS hoặc email theo thời gian. Việc “nhắc” hiện là trạng thái/bảng cảnh báo bên trong ứng dụng khi dữ liệu được tải hoặc giao diện được dựng lại; không được mô tả trong báo cáo như một dịch vụ gửi thông báo tự động đã hoàn tất.

〔CHÈN HÌNH 3.3: Sơ đồ luồng do nhóm vẽ: tạo nhắc → lưu ngày/km → tải hồ sơ → kiểm tra hoàn thành → so sánh ngày/km → hiển thị “Đến hạn” hoặc “Chưa đến hạn” → người dùng đánh dấu hoàn thành. Ghi rõ phép so sánh OR.〕

**Hình 3.3.** Quy trình xác định và hiển thị lịch nhắc đến hạn.

### 3.2.3. Bản đồ trung tâm và mở chỉ đường

Màn hình bản đồ yêu cầu danh sách cửa hàng đang hoạt động tại TP. Hồ Chí Minh từ API. Dữ liệu cửa hàng có thể gồm tên, hãng, địa chỉ, kinh độ/vĩ độ, điện thoại, liên kết nguồn và độ chính xác vị trí. Giao diện đặt tâm bản đồ ban đầu tại khu vực TP. Hồ Chí Minh, tải các tile bản đồ nền và tạo ghim cho những cửa hàng có tọa độ được đánh dấu phù hợp.

Người dùng có thể tìm theo tên hãng, trung tâm, đường hoặc khu vực; lọc theo hãng và khu vực; chỉ xem những điểm có thể ghim; hoặc chuyển sang danh sách. Chọn trung tâm sẽ mở thông tin chi tiết. Nút gọi dùng ứng dụng điện thoại mặc định; nút chỉ đường mở Google Maps bằng URL tìm kiếm địa chỉ của trung tâm.

Trong bộ dữ liệu thử nghiệm hiện có 10 cửa hàng đang mở với tọa độ. Đây là số liệu của dữ liệu thử nghiệm tại thời điểm kiểm tra, không phải cam kết số lượng trung tâm thực tế hoặc số liệu vận hành thương mại.

**Giới hạn cần nêu chính xác:** ứng dụng hiện chưa gọi API định tuyến để tính quãng đường/thời gian, chưa định vị GPS người dùng để sắp xếp cửa hàng gần nhất và chưa vẽ tuyến đường ngay trên bản đồ EV Care. Chức năng hiện tại là hiển thị ghim, tìm/lọc, xem danh sách/chi tiết và mở liên kết Google Maps bên ngoài.

〔CHÈN HÌNH 3.4: Ảnh chụp bản đồ có ghim; chèn thêm ảnh bộ lọc và chi tiết trung tâm nếu ảnh đầu không cho thấy các chức năng này. Có thể dùng ảnh Hình 2.4.4–2.4.5 nếu cùng phiên bản giao diện và đã ghi rõ nguồn “ảnh chụp ứng dụng EV Care”.〕

**Hình 3.4.** Kết quả hiển thị và tra cứu trung tâm trên bản đồ.

## 3.3. Kiểm thử ứng dụng (Testing)

### 3.3.1. Phương pháp và môi trường kiểm thử

Kiểm thử được thực hiện ở hai tầng. Tầng backend dùng `pytest` để kiểm tra quy tắc nghiệp vụ, xác thực dữ liệu, phân quyền và API. Tầng giao diện dùng Flutter widget test để kiểm tra các thành phần đặt lịch trên kích thước màn hình điện thoại, bao gồm bộ chọn ngày/giờ và việc mở lựa chọn cửa hàng. Những hành vi phụ thuộc dịch vụ tile bên ngoài, GPS thiết bị và mở Google Maps cần được kiểm tra thủ công trên thiết bị thật/emulator có kết nối mạng.

### 3.3.2. Các kịch bản kiểm thử tiêu biểu

| Mã | Kịch bản | Dữ liệu/Thao tác | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|
| TC-VEH-01 | Đăng ký xe hợp lệ | Nhập chủ xe, số khung, hãng, mẫu xe và kilomet hợp lệ | Xe được tạo và gắn với chủ sở hữu | Đạt trong bộ kiểm thử backend |
| TC-VEH-02 | Từ chối số khung trùng | Đăng ký xe với số khung đã tồn tại | Hệ thống từ chối, không tạo bản ghi trùng | Đạt trong bộ kiểm thử backend |
| TC-VEH-03 | Cập nhật kilomet | Tăng kilomet rồi thử giảm thấp hơn giá trị đã lưu | Chấp nhận giá trị tăng; từ chối giá trị giảm | Đạt trong bộ kiểm thử backend |
| TC-REM-01 | Tạo nhắc thiếu điều kiện | Tạo nhắc không có ngày và không có mốc kilomet | Backend từ chối dữ liệu | Đạt trong bộ kiểm thử backend |
| TC-REM-02 | Tạo nhắc theo ngày/km | Tạo nhắc có ít nhất một điều kiện | Dữ liệu nhắc được lưu và gắn đúng xe/chủ xe | Cần xác nhận thêm bằng kiểm thử tích hợp trên môi trường demo |
| TC-REM-03 | Đánh giá đến hạn và hoàn thành | Thử ngày đã đến, kilomet đạt ngưỡng và đánh dấu hoàn thành | Chỉ lịch chưa hoàn thành thỏa một trong hai điều kiện được hiện “Đến hạn” | Logic có trong giao diện; cần bổ sung test tự động cho các nhánh này |
| TC-APT-01 | Chọn ngày và giờ trên điện thoại | Mở biểu mẫu đặt lịch ở viewport 390×640; mở date picker/time picker | Hộp thoại không tràn hoặc gây lỗi bố cục | Đạt trong Flutter widget test |
| TC-APT-02 | Chọn xe và cửa hàng | Mở lựa chọn cửa hàng và chọn một cửa hàng mẫu | Lựa chọn được hiển thị lại trong biểu mẫu | Đạt trong Flutter widget test |

**Bảng 6.** Các kịch bản kiểm thử chức năng xe, lịch nhắc và đặt lịch.

| Mã | Kịch bản | Dữ liệu/Thao tác | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|
| TC-MAP-01 | Lọc danh sách cửa hàng theo thành phố | Gọi dịch vụ cửa hàng với thành phố “Hồ Chí Minh” | Chỉ yêu cầu dữ liệu theo thành phố đã chọn | Đạt trong kiểm thử đơn vị service; chưa thay thế kiểm thử render bản đồ |
| TC-MAP-02 | Tải tile, ghim và bộ lọc trên thiết bị | Mở bản đồ có mạng, tìm kiếm/lọc, chuyển danh sách và mở chi tiết | Tile và ghim hiển thị đúng; điều khiển hoạt động | Cần chụp kết quả kiểm tra thủ công trên thiết bị nộp báo cáo |
| TC-MAP-03 | Mở địa chỉ trên Google Maps | Từ chi tiết trung tâm bấm “Tìm địa chỉ trên Google Maps” | Hệ điều hành mở Google Maps/trình duyệt đến địa chỉ | Cần kiểm tra thủ công trên Android hoặc web |
| TC-NOTI-01 | Gửi thông báo tự động nền | Chờ đến hạn khi ứng dụng không mở | Không áp dụng: bản hiện tại chưa có dịch vụ push/SMS/email nền | Chưa triển khai; không ghi là đạt |

**Bảng 7.** Các kịch bản kiểm thử bản đồ và thông báo.

### 3.3.3. Kết quả kiểm thử

Tại lần kiểm thử dùng để lập bản thảo này, toàn bộ **72 kiểm thử backend** đều đạt và toàn bộ **5 Flutter test** đều đạt. Flutter test bao gồm kiểm tra biểu mẫu đặt lịch ở màn hình nhỏ, mở bộ chọn ngày/giờ, chọn cửa hàng và trường hợp bàn phím đang mở. Bộ backend có các nhóm kiểm tra quản lý xe, xác thực dữ liệu, lịch hẹn, phân quyền, hỗ trợ khách hàng, phụ tùng/tồn kho và thanh toán.

Một số cảnh báo tương thích của thư viện Pydantic/pytest và cảnh báo độ dài khóa JWT trong môi trường test xuất hiện nhưng không làm thất bại bộ kiểm thử. Các con số trên là kết quả tại thời điểm chạy lệnh, không phải số lượng kiểm thử đã chạy trên mọi thiết bị hay môi trường triển khai.

Kết quả tự động chưa chứng minh đầy đủ việc tải tile từ OpenStreetMap, độ chính xác địa lý của từng điểm, hoạt động GPS, mở ứng dụng Google Maps hoặc khả năng gửi thông báo nền. Những nội dung này cần được kiểm tra thủ công hoặc bổ sung kiểm thử tích hợp trước khi kết luận.

〔CHÈN HÌNH 3.5: Ảnh terminal sau khi chạy `python -m pytest -q`, thấy dòng tổng kết 72 passed. Chụp thêm ảnh terminal `flutter test` có “All tests passed!”. Không để lộ đường dẫn cá nhân hoặc nội dung biến môi trường nếu không cần thiết.〕

**Hình 3.5.** Kết quả chạy kiểm thử backend và giao diện Flutter.

## 3.4. Kết quả đạt được

Sau quá trình triển khai và kiểm thử, hệ thống đạt được các kết quả sau:

1. Xây dựng được ứng dụng Flutter có giao diện cho khách hàng và các vai trò vận hành, có thể chạy trên web và Android.
2. Khách hàng có thể quản lý hồ sơ xe, cập nhật kilomet, xem lịch sử dịch vụ và tạo/hoàn thành lịch nhắc gắn với xe.
3. Luồng lịch hẹn cho phép lựa chọn xe, trung tâm, loại dịch vụ và thời gian; các trạng thái được quản lý theo quy trình nghiệp vụ.
4. Hình thành được màn hình danh bạ trung tâm dịch vụ tại TP. Hồ Chí Minh, có bản đồ nền, ghim vị trí, tìm kiếm, bộ lọc, chế độ danh sách và chi tiết trung tâm.
5. Người dùng có thể mở liên kết Google Maps hoặc gọi điện từ thông tin trung tâm khi thiết bị hỗ trợ.
6. Backend lưu dữ liệu trên PostgreSQL và kiểm tra quyền truy cập đối với hồ sơ xe, lịch nhắc và các chức năng liên quan.
7. Bộ kiểm thử chạy được trên backend và Flutter; tại lần chạy ghi nhận, 72 kiểm thử backend và 5 Flutter test đều đạt.

Ở cơ sở dữ liệu demo tại thời điểm lập báo cáo có 23 hồ sơ xe, 21 lịch hẹn, 20 lịch nhắc và 10 cửa hàng đang mở có tọa độ. Đây là số dòng dữ liệu phục vụ kiểm thử, không phải số liệu người dùng hoặc hoạt động thương mại thực tế. Không sử dụng các số liệu này để suy luận tải hệ thống, doanh thu hoặc độ chính xác ngoài môi trường demo.

## 3.5. Đánh giá hệ thống

### Ưu điểm

- Các chức năng xe, lịch nhắc và lịch hẹn liên kết với nhau, giúp khách hàng theo dõi quy trình chăm sóc xe ở một ứng dụng.
- Quy tắc số kilomet không giảm và điều kiện tạo nhắc có kiểm tra ở tầng nghiệp vụ, hạn chế dữ liệu không hợp lệ.
- Màn hình bản đồ có cả chế độ ghim và danh sách; trung tâm thiếu tọa độ vẫn có thể tra cứu địa chỉ thay vì bị loại khỏi giao diện.
- Phân quyền theo vai trò giúp giới hạn thao tác và phạm vi dữ liệu cửa hàng.
- Có kiểm thử tự động cho các quy tắc backend và các tương tác quan trọng của biểu mẫu đặt lịch trên kích thước điện thoại.

### Hạn chế

- Nhắc lịch hiện dựa trên điều kiện ngày/km và được hiển thị khi ứng dụng tải/dựng giao diện; chưa có bộ lập lịch nền và dịch vụ gửi push notification, SMS hoặc email.
- Chưa có API tính khoảng cách, thời gian đến cửa hàng hoặc tuyến đường trong ứng dụng; Google Maps chỉ được mở thông qua liên kết ngoài.
- Độ chính xác ghim phụ thuộc dữ liệu tọa độ và trường độ chính xác của cửa hàng. Một điểm có tọa độ ước tính không nên được diễn giải là vị trí cửa vào chính xác.
- Tile bản đồ và liên kết dịch vụ ngoài phụ thuộc kết nối Internet, chính sách và tính sẵn sàng của nhà cung cấp.
- Kiểm thử tự động hiện chưa bao phủ đầy đủ việc render bản đồ trên mọi thiết bị, luồng GPS, thông báo nền và hành vi điều hướng ngoài ứng dụng.

Nhìn chung, EV Care đã có nền tảng phục vụ quản lý xe, lịch bảo dưỡng và tra cứu trung tâm. Để đưa vào sử dụng thực tế cần hoàn thiện gửi nhắc tự động, kiểm chứng dữ liệu vị trí và bổ sung kiểm thử tích hợp trên thiết bị/mạng thực tế.

# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 1. KẾT LUẬN

Đồ án đã khảo sát và xây dựng hệ thống EV Care nhằm hỗ trợ khách hàng quản lý thông tin xe điện, theo dõi lịch sử dịch vụ, tạo lịch nhắc bảo dưỡng và tra cứu trung tâm dịch vụ. Ứng dụng được triển khai bằng Flutter; backend cung cấp API bằng FastAPI và lưu dữ liệu bằng PostgreSQL. Các chức năng được tổ chức theo vai trò nhằm phục vụ cả khách hàng và nhân sự cửa hàng.

Kết quả chính gồm hồ sơ xe gắn với chủ sở hữu, cập nhật kilomet có kiểm tra không giảm, lịch nhắc theo ngày hoặc kilomet, luồng lịch hẹn theo trạng thái, và màn hình trung tâm dịch vụ có bản đồ, bộ lọc, danh sách và thông tin chi tiết. Bộ kiểm thử tại thời điểm đánh giá đạt 72 kiểm thử backend và 5 Flutter test.

Ưu điểm của hệ thống là tập trung thông tin xe và dịch vụ trong một quy trình, dễ thao tác trên thiết bị di động, có kiểm soát dữ liệu và phân quyền cơ bản, đồng thời cung cấp cách tìm trung tâm bằng bản đồ hoặc danh sách. EV Care có thể giúp khách hàng chủ động lưu hồ sơ và chuẩn bị lịch bảo dưỡng thay vì chỉ phụ thuộc vào ghi nhớ cá nhân; các cửa hàng cũng có thể tiếp nhận và theo dõi lịch hẹn trên cùng nền tảng.

Đồ án hiện là sản phẩm thử nghiệm, chưa phải dịch vụ thương mại đã được đánh giá trên quy mô lớn. Hệ thống chưa tự gửi thông báo nền, chưa tính quãng đường/chỉ đường bên trong ứng dụng và độ chính xác dữ liệu trung tâm cần được tiếp tục xác minh. Vì vậy, báo cáo không khẳng định các khả năng này đã hoàn thiện. Dù còn giới hạn, kết quả đã tạo nền tảng có thể mở rộng thành một công cụ hỗ trợ chăm sóc xe điện thuận tiện hơn cho khách hàng và cửa hàng.

## 2. HƯỚNG PHÁT TRIỂN

### 2.1. Phát triển tính năng S.O.S – gọi cứu hộ khẩn cấp

Bổ sung nút S.O.S trên bản đồ hoặc trang chủ để khách hàng chủ động yêu cầu hỗ trợ khi xe gặp sự cố. Luồng đề xuất gồm xác nhận yêu cầu, xin quyền truy cập vị trí, gửi tọa độ và thông tin xe đến nhân viên tiếp nhận, hiển thị trạng thái xử lý, cho phép hủy yêu cầu và cung cấp số điện thoại khẩn cấp. Cần thiết kế cơ chế chống bấm nhầm, xác thực người gửi, giới hạn quyền xem vị trí và thời hạn lưu dữ liệu vị trí. Đây là chức năng an toàn, cần thử nghiệm vận hành và quy trình ứng cứu trước khi triển khai thật.

### 2.2. Tích hợp AI hỗ trợ dự đoán lỗi xe

Nghiên cứu mô hình dự đoán dựa trên dữ liệu đủ lớn và đã được làm sạch, chẳng hạn loại xe, tuổi xe, kilomet, tình trạng pin và lịch sử sửa chữa. Giai đoạn đầu nên chỉ đưa ra gợi ý bảo dưỡng có giải thích và mức độ tin cậy, không tự chẩn đoán thay kỹ thuật viên. Cần có sự đồng ý của người dùng, ẩn danh dữ liệu, kiểm soát sai lệch giữa các dòng xe và đánh giá mô hình với dữ liệu thực tế trước khi đưa ra khuyến nghị.

### 2.3. Xây dựng đánh giá trung tâm dịch vụ từ cộng đồng

Bổ sung đánh giá sao và nhận xét cho trung tâm sau khi khách hàng hoàn thành dịch vụ. Chỉ tài khoản có lịch sử sử dụng dịch vụ phù hợp mới được đánh giá; hỗ trợ báo cáo nội dung vi phạm, kiểm duyệt, phản hồi của trung tâm và phát hiện đánh giá bất thường. Cần tách đánh giá trung tâm khỏi đánh giá phụ tùng để người dùng hiểu rõ đối tượng được chấm điểm. Dữ liệu đánh giá cần được quản lý theo chính sách quyền riêng tư và điều khoản sử dụng.

### 2.4. Hoàn thiện thông báo và bản đồ

Xây dựng dịch vụ nền có lịch chạy định kỳ để phát hiện lịch sắp đến hạn và gửi push notification/email theo lựa chọn của người dùng; bổ sung tùy chọn bật/tắt và chống gửi lặp. Tích hợp nhà cung cấp định tuyến phù hợp để tính khoảng cách, thời gian dự kiến và tuyến đường, đồng thời cho phép sắp xếp trung tâm gần nhất. Dữ liệu GPS chỉ được lấy sau khi người dùng cấp quyền và phải có phương án tra cứu bằng địa chỉ khi quyền vị trí bị từ chối.

---

Ảnh giao diện nên chụp trực tiếp từ phiên bản đang chạy, thống nhất kích thước/thiết bị, cắt bỏ khoảng trống thừa và đặt chú thích ngay bên dưới. Nếu dùng ảnh điện thoại, nên dùng cùng một kích thước viewport khoảng 390 × 844 cho các hình giao diện để dễ đối chiếu. Không dùng mockup minh họa thay cho ảnh chụp kết quả thật mà không ghi rõ đó là mockup.
