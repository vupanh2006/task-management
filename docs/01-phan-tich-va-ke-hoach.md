# Đối chiếu với đề bài và kế hoạch

Đề: "Project môn Cloud Computing, Triển khai ứng dụng quản lý công việc trên cloud". Đề này **không** yêu cầu Kubernetes.

## 1. Yêu cầu bắt buộc

| Yêu cầu | Trạng thái | Ở đâu |
|---|---|---|
| Đăng ký, đăng nhập, CRUD công việc, lưu database | Xong | `backend/`, `frontend/` |
| Lọc Chưa hoàn thành / Đã hoàn thành | Xong | Trang Công việc |
| Endpoint `/health` | Xong | `backend/app/main.py` |
| Dữ liệu mẫu cho giảng viên | Xong | Biến `DEMO_PASSWORD` |
| Dockerfile, `.dockerignore`, tag phiên bản | Xong | Thư mục gốc |
| Bí mật qua biến môi trường, không có trong Git | Xong | `.env.example`, `.gitignore` |
| Sơ đồ kiến trúc | Xong, đối chiếu lại sau khi triển khai | `docs/architecture.png` |
| URL công khai trên cloud | **Chưa** | Railway |
| Log và ít nhất một số liệu giám sát | **Chưa có ảnh** | Logs, Metrics của Railway |
| Theo dõi chi phí | **Chưa có ảnh** | Trang Usage của Railway |
| Xác thực đa yếu tố cho tài khoản | **Chưa** | GitHub, Railway |
| Kiểm thử T1–T7 trên cloud | **Chưa** | `docs/test-results.md` |
| Chạy được trên máy ít nhất 2 thành viên | **Mới 1 máy** | `scripts/chay-local.bat` |
| Một thành viên khác triển khai lại theo README | **Chưa** | `README.md` |

## 2. Sản phẩm nộp

| Sản phẩm | Trạng thái |
|---|---|
| Link Git | Có |
| Link ứng dụng đang chạy | Chưa |
| Báo cáo PDF 10–20 trang | Chưa, cần ảnh từ cloud |
| Slide | Chưa |
| Video demo 5–7 phút | Chưa, nhóm tự quay |
| Bảng phân công và tỷ lệ đóng góp | Chưa, nhóm tự thống nhất |

## 3. Điểm cộng

| Mục | Điểm | Trạng thái |
|---|---|---|
| CI/CD tự động | +0,5 | GitHub Actions kiểm thử và build; Railway tự triển khai khi có code mới (cần bật) |
| HTTPS và tên miền | +0,25 | Railway cấp HTTPS và tên miền con; hỏi giảng viên có tính không |
| Sao lưu và khôi phục được kiểm chứng | +0,25 | Đã thử, chạy lại trong CI |
| Kiểm thử tải | +0,25 | Có script và phân tích, đo lại trên cloud |
| Infrastructure as Code | +0,5 | Chưa làm |

## 4. Lựa chọn kỹ thuật

| Lựa chọn | Lý do |
|---|---|
| Railway | Đề cho phép platform as a service. Dùng thử không cần thẻ, có sẵn PostgreSQL, log và số liệu |
| Một container cho cả giao diện và API | Một địa chỉ, không vướng CORS, ít tốn tài nguyên. Hai phần vẫn tách thư mục |
| FastAPI | Tự kiểm tra dữ liệu vào, tự sinh tài liệu tại `/api/docs` |
| JWT | Khởi động lại ứng dụng không làm người dùng bị đăng xuất |

## 5. Ước tính chi phí một tháng

Đơn giá Railway: RAM 10 USD/GB, vCPU 20 USD, ổ đĩa 0,15 USD/GB, dữ liệu ra 0,05 USD/GB.
Giả định chạy liên tục, ít người dùng; thay bằng số thật trong Metrics sau khi triển khai.

| Khoản | Giả định | USD |
|---|---|---|
| RAM ứng dụng | 0,15 GB | 1,50 |
| RAM database | 0,15 GB | 1,50 |
| CPU cả hai | trung bình 0,03 vCPU | 0,60 |
| Ổ đĩa | 0,5 GB | 0,08 |
| Dữ liệu ra | 1 GB | 0,05 |
| **Tổng** | | **3,73** |

## 6. Phân công

Đề ghi nhóm 5 sinh viên, nhóm hiện có 3. Mọi người đều phải trình bày.

| Vai trò | Việc còn lại |
|---|---|
| Phát triển ứng dụng | Trình bày giao diện và API, quay phần demo |
| Database và kiểm thử | Làm T1–T7 trên cloud, đo tải, chụp ảnh |
| Cloud/DevOps và tài liệu | Triển khai Railway, log, chi phí, báo cáo |
