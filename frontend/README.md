# EV Care

Ứng dụng quản lý hồ sơ xe máy điện, lịch bảo dưỡng, báo giá và bản đồ trung tâm
cho nhiều hãng. Các mẫu xe tiêu biểu hiện có Dat Bike, VinFast và YADEA. Danh
bạ trung tâm được nhập từ nguồn công khai của Dat Bike và YADEA; danh bạ
VinFast chưa được bổ sung nên không hiển thị như thể đã xác minh.

Danh bạ được lưu trong PostgreSQL của ứng dụng và API bản đồ đọc trực tiếp từ
`/api/v1/stores/active`. Snapshot hiện có 267 tọa độ YADEA do Photon ước tính;
những điểm còn lại mở liên kết bản đồ do hãng cung cấp. Tọa độ Dat Bike cũng
được ước tính, không phải vị trí mặt tiền đã được hãng xác nhận. Nguồn gốc
trang YADEA là danh bạ cửa hàng/đại lý; hãy gọi trước để xác nhận nơi đó nhận
bảo hành cho mẫu xe cụ thể. Bản đồ dùng OpenStreetMap và có ghi công.

Tạo/refresh danh bạ từ thư mục gốc:

```powershell
py -3.13 backend\scripts\import_service_centers.py
```

Geocoding YADEA là tùy chọn, cần vài phút và tọa độ chỉ mang tính ước tính:

```powershell
py -3.13 backend\scripts\import_service_centers.py --geocode-yadea
```

Run `flutter pub get` and then start the app as usual.

## Service features

- Customers can book a service appointment, follow its status, approve or decline
  a quote, view repair evidence, and view an invoice after a store completes the
  appointment and records the final total. Customers can pay invoices in cash
  at the center or by SePay QR transfer. SePay transfers are confirmed by a
  signed webhook; store staff confirm cash receipts in the service workspace.
- Vehicle profiles store purchase/warranty dates and odometer readings.
  Maintenance reminders can be based on a date, odometer reading, or both;
  reminders are currently in-app and do not send push notifications.
- Support requests are tracked in the app and handled by admins.
- Staff and store managers can handle appointments and quotes only for their
  assigned store. Admins manage users, roles, service centers and the public
  catalog.

The backend must be running with its database migrations/startup initialization
completed. Customer and staff APIs require a valid access token; support replies
are limited to admins, while staff and manager appointment operations are scoped
to the user's assigned store.

Public registration always creates a customer account. To bootstrap the first
administrator, register and verify the intended account, then promote it once
using an authorized PostgreSQL session:

```sql
UPDATE users SET role = 'admin', store_id = NULL
WHERE email = 'your-admin-email@example.com';
```

After that, admins can assign staff and managers to a center in the app's
**Quản trị → Người dùng** screen. No default administrator password or demo
account is created.

## Public data and prices

Danh mục mẫu xe gồm một số sản phẩm và giá niêm yết trên trang chính thức của
Dat Bike, VinFast và YADEA. Giá được kiểm tra ngày 06/11/2026, có liên kết
nguồn trên màn hình và có thể thay đổi. Đây là giá hãng công bố, không phải báo
giá sửa chữa.

Danh bạ hiện gồm 70 địa điểm Dat Bike và 421 mục YADEA được đọc từ trang
danh bạ chính thức. Giá công khai xác minh được trong danh mục phụ tùng hiện
chỉ gồm 7 phụ kiện Dat Bike. Không có giá phụ tùng công khai đã xác minh cho
VinFast/YADEA nên ứng dụng để trống giá thay vì tự ước lượng. Trung tâm tự nhập
tồn kho và báo giá công sửa chữa.

Refresh danh mục sản phẩm Dat Bike trước khi build backend:

```powershell
py -3.13 backend\scripts\import_datbike_products.py
Set-Location backend
docker compose up --build -d
```

Tọa độ địa lý là ước tính; hãy xác minh bằng danh bạ chính thức hoặc bản đồ
trước khi đến trung tâm.

This app is not connected to Dat Bike's private customer or service systems.
Customer profiles, vehicles, appointments, inventory quantities, and repair
history are not public, so the app does not prefill them. Users create their
own profiles and records; staff must enter real stock and service quotes.
Dat Bike has no public service-labor price list, so no repair prices are
invented. A connection to Dat Bike's internal systems requires an authorized
company API and credentials.

## Run the backend and PostgreSQL

In PowerShell, copy the example environment file, replace the placeholder
passwords with random values, then start the services:

```powershell
Copy-Item backend\.env.example backend\.env
Set-Location backend
docker compose up --build -d
docker compose ps
```

The API is available at `http://localhost:8000`; PostgreSQL is bound to
localhost only. Startup imports only the public store directory and the
publicly priced accessories. It creates no demo accounts, customer vehicles, or
appointments. `backup.sql` contains schema only; use `pg_dump` for a real
database backup and do not commit customer data. Use `docker compose down` to
stop the services without deleting the database volume.

## SePay payment setup

Set `SEPAY_BANK`, `SEPAY_ACCOUNT_NUMBER`, `SEPAY_ACCOUNT_NAME`, and
`SEPAY_WEBHOOK_SECRET` in `backend\.env`. Keep the webhook secret private and
never commit `backend\.env`. In SePay, create a webhook for incoming transfers
using **HMAC-SHA256** and JSON, with this URL:

```text
https://<your-public-api-host>/api/v1/payments/sepay/webhook
```

Use the same secret in SePay and `SEPAY_WEBHOOK_SECRET`. The app creates an
invoice-specific transfer reference and QR code; the backend marks an invoice
paid only after a valid signed webhook matches the configured account, exact
amount, and reference. Test this with SePay's test mode before enabling it for
real transactions. Leave the SePay variables unset to disable online payment;
cash payment remains available.
