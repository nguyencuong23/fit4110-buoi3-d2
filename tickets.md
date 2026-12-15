# Việc cần xác nhận trước Buổi 4

## T-04 • Phân quyền v1.2.0

D4 chỉ đọc chi tiết, D5 chỉ đọc danh sách. Hai bên đều gọi được health. Đã thử chéo, cả hai trả 403 (evidence/local-f676f45b.json). D2 cấp token riêng và chờ xác nhận liên máy.

## T-01 • Chuyển hợp đồng D2 từ 1.0.0 sang 1.1.0

D2 thông báo D4/D5 trước khi tích hợp. GET /health và hai GET borrowers trước đây không cần token. Gọi lại không có Authorization sẽ nhận 401 (local-10-da949802, evidence/local-f0891be2.json). Từ v1.2.0 gửi Bearer riêng theo nhóm để nhận 200. Thay đổi này gây mất tương thích với collection cũ. Thêm POST cho admin, code và requestId bên cạnh error/message, header X-Request-Id. Chờ consumer xác nhận. Hạn chưa chốt.

## T-02 • Kiểm tra liên máy

D2 chạy start.cmd, D4/D5 theo registry.md gọi health, chi tiết hoặc danh sách, rồi ID -1. Cần 200 và 404 cùng log tương ứng. Hiện mới có bằng chứng local. Chờ hai máy, chưa xác nhận lịch.

## T-03 • Client và FE

Đặt SERVICE1 theo README, để trống SERVICE2_URL và chạy client_two_services.py. BE2 thiếu cấu hình nên chưa thể hiển thị hai kết quả thật. Cần xác nhận URL, path, quyền, nhóm FE và lịch thử. Chưa có giao diện. Chưa hẹn thử tạm dừng dịch vụ phụ thuộc.
