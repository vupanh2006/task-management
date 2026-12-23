# Kết quả kiểm thử

## Trên cloud (theo bảng T1–T7 của đề)

Chưa triển khai. Điền sau khi có URL công khai, mỗi dòng kèm một ảnh trong `screenshots/cloud/`.

| Mã | Tình huống | Cách thử | Kết quả | Ảnh |
|---|---|---|---|---|
| T1 | Mở URL công khai | Mở bằng điện thoại, không dùng wifi trường | | |
| T2 | Đăng ký và đăng nhập | Tạo tài khoản mới, đăng xuất, đăng nhập lại | | |
| T3 | Thêm, sửa, xoá công việc | Làm trên web rồi xem bảng `tasks` trong database | | |
| T4 | Khởi động lại ứng dụng | Bấm Restart trên Railway rồi đăng nhập lại | | |
| T5 | Gọi `/health` | Mở `<URL>/health` | | |
| T6 | Gửi dữ liệu không hợp lệ | Đăng ký với email sai hoặc mật khẩu ngắn | | |
| T7 | Xem log | Tìm request của T6 (mã 422) trong Logs | | |

## Trước khi triển khai (23/12/2026)

Chạy trong môi trường Linux của Claude, với PostgreSQL 16. Image build từ `Dockerfile` trên image gốc thay thế.

| Mã | Đã thử | Kết quả |
|---|---|---|
| T1–T3 | Trình duyệt tự động: đăng ký, đăng nhập, thêm, sửa, xoá, lọc, tìm, phân trang, đổi mật khẩu | Đạt |
| T4 | Khởi động lại container rồi đăng nhập lại | Đạt |
| T5 | `/health` khi bình thường và khi mất database | 200 và 503 |
| T6 | Email sai, mật khẩu ngắn, tên trống, token giả, sửa việc của người khác | 422, 401, 404, ứng dụng không dừng |
| T7 | Log có từng request và dòng "Dữ liệu không hợp lệ" | Đạt |
| | 18 bài kiểm thử tự động trên PostgreSQL và SQLite | 18/18 đạt |

### Sao lưu và khôi phục database

`pg_dump` → xoá toàn bộ người dùng (đăng nhập trả 401) → `pg_restore` (đăng nhập trả 200). GitHub Actions lặp lại bài này sau mỗi lần push.

### Kiểm thử tải

`GET /api/tasks`, 10 giây mỗi mức, máy khách và máy chủ chung một máy 2 CPU:

| Người dùng đồng thời | Request/giây | Trung vị (ms) | P95 (ms) | Lỗi |
|---|---|---|---|---|
| 1 | 187,6 | 5 | 6 | 0/1876 |
| 5 | 208,5 | 24 | 31 | 0/2088 |
| 10 | 186,9 | 52 | 72 | 0/1873 |
| 20 | 189,9 | 101 | 148 | 0/1917 |

Số request mỗi giây đứng yên quanh 190–210 dù tăng người dùng, còn thời gian chờ tăng theo: ứng dụng chạy một tiến trình và đã chạm giới hạn xử lý. Chưa có lỗi ở 20 người cùng lúc. Cần đo lại trên cloud bằng `scripts/kiem-thu-tai.bat`, vì số liệu trên không tính đường truyền Internet.
