# AssetDesk D2 • nội bộ lớp

IP đọc từ adapter Radmin VPN 26.148.31.99. Base URL dự kiến http://26.148.31.99:8000. Chưa kiểm liên máy.

| Consumer | Method và path | Bearer demo | Thành công |
|---|---|---|---|
| D4, D5 | GET /health | Token riêng từng nhóm | 200 status ok |
| D4 | GET /api/v1/borrowers/1 | TOKEN_D4 | 200 id, full_name |
| D5 | GET /api/v1/borrowers | TOKEN_D5 | 200 mảng người mượn |
| Người tạo | POST /api/v1/borrowers | TOKEN_D2 | 201 người mượn |

Admin cũng có quyền GET. Trong tab Authorization chọn Bearer Token và chỉ nhập giá trị token. Nếu tự nhập header thì dùng Authorization: Bearer <giá trị token riêng>. Gửi X-Request-Id khác nhau cho từng lần gọi. Dữ liệu mẫu có ID 1–5.
