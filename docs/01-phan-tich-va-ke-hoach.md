# Giai đoạn 1: phân tích và kế hoạch

## 1. Yêu cầu bắt buộc và thang điểm

| Điểm | Nội dung | Việc phải có |
|---|---|---|
| 2 | Docker, registry | Dockerfile riêng cho frontend và backend; image trên Docker Hub có tag `v1`, `v2`; không dùng `latest` |
| 2 | Dựng cluster | 3 máy ảo cloud tên `cp`, `worker1`, `worker2`; cài bằng kubeadm; có CNI; `kubectl get nodes` đủ 3 node Ready |
| 2,5 | Triển khai | Namespace riêng; mỗi thành phần là Deployment từ 2 replicas, có mặt trên cả 2 worker; Service; NodePort hoặc Ingress; tất cả bằng YAML và `kubectl apply` |
| 1,5 | Vận hành | Scale lên 4; cập nhật v2 rồi rollback; tắt một worker, quan sát và giải thích |
| 2 | Báo cáo, demo | Git, PDF tối đa 10 trang (sơ đồ cluster, các bước, ảnh, khó khăn), thuyết trình 8–10 phút |

**Cần hỏi lại giảng viên:** đề ghi hạn nộp 19/11/2026 và nhóm 5 sinh viên. Nhóm có 3 người và ngày bắt đầu là 23/12/2026.

## 2. Máy tính hiện tại (kiểm tra ngày 23/12/2026)

| Mục | Kết quả | Đánh giá |
|---|---|---|
| Máy | HP 15s-fq2xxx, Core i3-1115G4 | Đủ để viết code |
| RAM | 8 GB, lúc kiểm tra còn trống 627 MB | Đúng mức tối thiểu của Docker Desktop, sẽ rất chật |
| Windows | 11 Pro, bản dựng **21996** | Không đạt: Docker Desktop cần 22631 trở lên |
| Ảo hoá | Đã bật | Đạt |
| Python 3.13, Git, VS Code, PyCharm | Có trong danh sách ứng dụng | Đạt |
| Ổ đĩa | Còn trống 7 GB | Ít, thêm lý do không cài Docker |
| Docker Desktop | Không thấy trong danh sách ứng dụng | Chưa có |

Bản dựng 21996 có trước bản Windows 11 phát hành chính thức (22000).

**Quyết định:** không cài Docker trên máy này. GitHub Actions build, chạy thử bằng Docker Compose và đẩy image lên Docker Hub. Máy ảo cloud cũng chạy được Docker khi cần demo lệnh `docker build`.

## 3. Kiến trúc

```
Người dùng ──> NodePort ──> Service frontend ──> Pod nginx (2, chia 2 worker)
                                                     │ /api
                                                     v
                            Service backend ──> Pod FastAPI (2, chia 2 worker)
                                                     │
                                                     v
                            Service db ──> Pod PostgreSQL (1) ──> ổ đĩa bền vững
```

| Lựa chọn | Lý do |
|---|---|
| nginx chuyển tiếp `/api` | Trình duyệt chỉ cần một địa chỉ, không vướng CORS, backend không lộ ra ngoài |
| JWT | Backend không giữ phiên đăng nhập trong bộ nhớ, nên Pod nào trả lời cũng được |
| PostgreSQL chỉ 1 Pod | Hai Pod cùng ghi một thư mục dữ liệu sẽ làm hỏng dữ liệu. Yêu cầu 2 replicas áp dụng cho frontend và backend, là hai thành phần đề nêu |
| containerd trên các node | Kubernetes không dùng Docker Engine trực tiếp; image do Docker build vẫn chạy bình thường |

**Điểm yếu phải nói thật khi bảo vệ:** PostgreSQL gắn với ổ đĩa của một node. Tắt đúng node đó thì trang web vẫn mở nhưng không đăng nhập hay xem việc được. Dự kiến đặt database trên `worker1` và tắt `worker2` trong thí nghiệm.

## 4. Cloud (chưa tạo gì, chưa phát sinh chi phí)

| Phương án | Ưu đãi | Thẻ thanh toán | Nhận xét |
|---|---|---|---|
| **Azure for Students** | 100 USD, dùng trong 12 tháng | Không cần | Nên thử trước. Cần email trường, đủ 18 tuổi, học toàn thời gian |
| Google Cloud Free Trial | 300 USD, dùng trong 90 ngày | Cần, để xác minh | Dự phòng. Không xin tăng hạn mức được trong thời gian dùng thử |

- Cấu hình dự kiến: 3 máy, mỗi máy 2 vCPU, 4 GB RAM, Ubuntu 24.04. Tổng 6 vCPU, phải kiểm tra hạn mức vCPU của tài khoản trước.
- Kubernetes 1.37 (bản vá 1.37.4). Bản 1.38.0 mới ra ngày 16/12/2026 nên chưa chọn.
- Tắt (deallocate) máy khi không dùng. Báo giá cụ thể theo vùng trước khi tạo.

## 5. Phân công

| | Làm | Phải tự giải thích được |
|---|---|---|
| **Thành viên 1**, frontend | `frontend/`, giao diện v2 cho thí nghiệm update, ảnh chụp, slide | Vì sao gọi `/api` mà không ghi địa chỉ backend; nginx làm gì; chống XSS bằng `textContent` |
| **Thành viên 2**, backend | `backend/`, kiểm thử, database, câu hỏi vấn đáp | JWT và Secret dùng chung; `/health` khác `/ready`; khoá khi nhiều Pod cùng tạo bảng |
| **Thành viên 3**, DevOps | Dockerfile, CI, máy ảo, kubeadm, YAML, báo cáo | Control plane và worker; CNI; rolling update; node hỏng thì Pod ra sao |

Để cả nhóm hiểu toàn bộ: sau mỗi giai đoạn, người phụ trách trình bày 10 phút và **một người khác** demo lại phần đó.

| Buổi | Việc | Xong khi |
|---|---|---|
| 1 | Chạy website trên máy, đọc code, tạo GitHub và Docker Hub | Cả 3 người mở được website |
| 2 | Đẩy v1 lên Docker Hub | Thấy tag `v1` trên Docker Hub |
| 3 | Tạo 3 máy ảo, kubeadm, CNI | 3 node Ready |
| 4 | Viết YAML và triển khai | Mở website bằng IP của node |
| 5 | Bốn thí nghiệm, chụp ảnh | Đủ ảnh cho từng thí nghiệm |
| 6–7 | Báo cáo, slide, tập vấn đáp | Tập đủ 8–10 phút, 2 lần |

## 6. Kết quả kiểm thử giai đoạn 2

Website đã mở được trên máy Windows của nhóm bằng `chay-local.bat` (23/12/2026). Các kiểm thử dưới đây chạy trong môi trường Linux của Claude:

- 13 bài kiểm thử API đạt trên cả PostgreSQL và SQLite.
- Kịch bản trình duyệt tự động (đăng ký, thêm, sửa, xoá, lọc, tìm, phân trang, đổi mật khẩu, đăng xuất) đạt qua nginx + PostgreSQL và ở chế độ `chay_local.py`; không tràn ngang ở 390, 820 và 1100 px.
- 4 backend khởi động cùng lúc trên database trống: đều chạy, không lỗi.
- Tắt PostgreSQL: `/api/health` vẫn 200, `/api/ready` trả 503; bật lại thì tự hồi phục.
- Hai Dockerfile build và chạy được trên **image gốc thay thế** (môi trường này không tải được từ Docker Hub). Ngày 23/12/2026 GitHub Actions đã build với image gốc thật và chạy cả hệ thống bằng Docker Compose thành công.
- Ảnh chụp thật nằm trong `screenshots/giai-doan-2/`.
