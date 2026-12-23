# Kết quả kiểm thử

## Trên cloud (theo bảng T1–T7 của đề)

Railway, 23/12/2026. Ảnh trong `screenshots/cloud/`, địa chỉ IP trong log đã được che.

| Mã | Tình huống | Kết quả quan sát được | Đánh giá | Ảnh |
|---|---|---|---|---|
| T1 | Mở URL công khai | Trang web hiển thị bình thường qua HTTPS | Đạt | `t1-tong-quan.jpg` |
| T2 | Đăng ký và đăng nhập | Tạo tài khoản mới, vào được trang Tổng quan trống, đăng xuất rồi đăng nhập lại. Log: đăng ký 201, một lần nhập sai mật khẩu 401, đăng nhập 200 | Đạt | `t2-tai-khoan-moi.jpg`, `t2-log-dang-ky-dang-nhap.jpg` |
| T3 | Thêm, sửa, xoá công việc | Từ 9 lên 10 việc, đổi được tên và trạng thái, xoá xong còn 9. Log: `DELETE /api/tasks/10` mã 204 | Đạt | `t3-them.jpg`, `t3-xoa.jpg`, `t3-sau-khi-xoa.jpg` |
| T4 | Khởi động lại ứng dụng | Container được thay mới, công việc vừa tạo vẫn còn | Đạt | `t4-du-lieu-con-sau-trien-khai-lai.jpg` |
| T5 | Gọi `/health` | `{"status":"ok","database":"ok","version":"v3"}` | Đạt | `t5-health.jpg` |
| T6 | Gửi dữ liệu không hợp lệ | Email sai, mật khẩu ngắn: 422. Không có token: 401. `/health` sau đó vẫn 200 | Đạt | `t6-t7-log-422.jpg` |
| T7 | Xem log | Lọc "422" ra đúng hai request của T6 | Đạt | `t6-t7-log-422.jpg`, `t7-log-request.jpg` |

T4 còn được thử khi chuyển vùng từ Amsterdam sang Singapore: Railway chép 113,27 MB của volume, ứng dụng thử kết nối lại 12 lần rồi tự chạy, dữ liệu còn nguyên (`chuyen-vung-ams-sin.jpg`).

Giám sát: `giam-sat-ung-dung.jpg`, `giam-sat-database.jpg`. Chi phí: `chi-phi-usage.jpg`. CI: `github-actions.jpg`.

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
