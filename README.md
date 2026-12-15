# FIT4110 • Buổi 3 • AssetDesk D2

D4 gọi GET /api/v1/borrowers/{id} để xác nhận người nhận thiết bị trước khi lưu phiếu bàn giao. D5 lấy danh sách. Xem registry.md và thay đổi v1.2.0 trong tickets.md.

## Chạy trên Windows

Dùng Python 3.12. Mở PowerShell tại Buổi 3, chạy `.\start.cmd` và giữ cửa sổ log. Lần đầu cần Internet để cài thư viện. Server dùng 0.0.0.0:8000, SQLite assetdesk.db tự tạo với 5 người mượn giả. Chỉ chạy trong mạng lab được phép, giới hạn tường lửa cho máy nhóm. Token demo công khai trong bài, tuyệt đối không dùng dữ liệu thật. Ctrl+C để dừng.

## Gọi bằng Postman

1. D2 import postman/collection.json và chọn postman/environment.json (chứa cả ba token, chỉ giữ tại D2). Mặc định gọi http://127.0.0.1:8000 tại provider. Chỉ gửi riêng hai file trong postman/private/D4 hoặc D5 cho đúng nhóm. Họ import cả hai và chọn environment của mình. Nếu đổi token hoặc IP cần cập nhật lại các bản gửi riêng. Kiểm tra lại IP nếu adapter thay đổi.
2. Gọi Health rồi D4 chi tiết hoặc D5 danh sách. Collection đã cài sẵn Bearer, tạo X-Request-Id mới mỗi lần Send và kiểm tra status cùng header phản hồi. Mở Headers của response để tìm ID trong log. Khi chụp cần thấy URL IP đã thay thật, method, status, JSON và ID. Có thể nhập trực tiếp URL nếu Postman chỉ hiện biến.
3. Ghi dự đoán trước khi thử GET /api/v1/borrowers/-1 (404). Lưu response và log cùng ID mới. POST tạo mới với TOKEN_D2 cần student_code duy nhất, full_name, class_name, email hợp lệ. Nếu mất phản hồi POST, kiểm log và danh sách trước khi gửi lại.
4. Lưu evidence/01-health-provider.png, 02-endpoint-consumer.png, 03-log-provider.png, 04-ca-loi.png. Bổ sung ảnh health consumer và endpoint local cho mục 3, log ca lỗi cho mục 4. Cắt bỏ thông tin cá nhân.

## Kết quả tại máy

Chạy `.\.venv\Scripts\python.exe -X utf8 verify.py` để kiểm tra lại qua HTTP với DB tạm. Script đọc request trong collection và kiểm hợp đồng YAML, không chạy JavaScript Postman. Mỗi lần tạo tệp kết quả riêng.

18/18 ca đúng dự kiến trên 127.0.0.1, xem [JSON kết quả](evidence/local-f676f45b.json).

| Ca | HTTP | X-Request-Id |
|---|---|---|
| GET /health | 200 | local-01-f676f45b |
| GET /api/v1/borrowers/1 | 200 | local-02-a42ae107 |
| GET /api/v1/borrowers/-1 | 404 | local-04-0fab7016 |
| POST tạo mới | 201 | local-05-8e128c26 |

Các ca còn lại gồm danh sách 200, thiếu tên 400, trùng mã 409, thiếu hoặc sai token 401 và D4/D5 tạo mới 403. Mã 500 và 503 chưa thử trên hệ thống nhóm.

## Kết quả liên máy

Provider D2, consumer dự kiến D4/D5. Chưa có ảnh Radmin. Sau khi chạy, ghi mã hai máy, URL, status, ID, đường dẫn ảnh và dòng log cho cả hai ca tại đây. Cập nhật bản phiếu D2_DRAFT riêng. Không dùng dữ liệu local thay cho liên máy.

## Client hai BE và phụ thuộc

Trong PowerShell đặt các biến trước khi chạy client. Thay BE2 bằng thông tin nhóm xác nhận. Bỏ SERVICE2_TOKEN nếu BE2 công khai.

```powershell
$env:SERVICE1_URL='http://26.148.31.99:8000'
$env:SERVICE1_PATH='/api/v1/borrowers'
$env:SERVICE1_TOKEN='<giá trị TOKEN_D2>'
$env:SERVICE2_URL='http://<IP_BE2>:<port>'
$env:SERVICE2_PATH='/<path-v1>'
.\.venv\Scripts\python.exe -X utf8 client_two_services.py
```

Hai GET chạy độc lập, thử lại một lần sau timeout hoặc 503. Chưa có FE. Thử phụ thuộc là tùy chọn. Chỉ khi đã hẹn nhóm kia, đặt DEPENDENCY_URL, DEPENDENCY_PATH (mặc định /health), DEPENDENCY_TOKEN nếu cần trước khi chạy server. Gọi GET /demo/downstream với <giá trị TOKEN_D2> trước và trong lúc nhóm kia tạm dừng, sau đó xác nhận /health của họ về 200. Mã 503 do D2 phát sinh. NOT_CONFIGURED không phải bằng chứng BE kia đã tắt.

## Nộp

Kiểm tra tệp trước khi đẩy vào kho Private fit4110-buoi3-d2. Không đưa DB, môi trường thật, thông tin cá nhân hoặc bí mật vào Git. Mời giảng viên, sau khi push ghi URL, thời điểm và kết quả `git log -1 --format=%h` vào phiếu.
