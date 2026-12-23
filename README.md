# Sổ Việc: website quản lý công việc

Bài tập nhóm: đóng gói ứng dụng web bằng Docker và triển khai lên cluster Kubernetes 1 control plane + 2 worker.

```
Trình duyệt ──> Frontend (nginx) ──/api──> Backend (FastAPI) ──> PostgreSQL
```

| Thư mục | Nội dung |
|---|---|
| `frontend/` | HTML, CSS, JavaScript thuần; `nginx.conf`; Dockerfile |
| `backend/` | FastAPI, SQLAlchemy, JWT; kiểm thử trong `tests/`; Dockerfile |
| `docker-compose.yml` | Chạy thử cả 3 thành phần trên một máy |
| `.github/workflows/ci.yml` | GitHub kiểm thử, build và đẩy image lên Docker Hub |
| `k8s/` | File YAML cho Kubernetes |
| `scripts/` | Chạy nhanh trên Windows không cần Docker |
| `docs/` | Phân tích đề, kiến trúc, kế hoạch nhóm |

## Trạng thái

- [x] Giai đoạn 1: phân tích và chuẩn bị
- [x] Giai đoạn 2: website, đã kiểm thử
- [x] Giai đoạn 3: Docker, image `v1` trên Docker Hub: `panhh/soviec-backend`, `panhh/soviec-frontend`
- [ ] Giai đoạn 4–7: cloud, Kubernetes (đã viết YAML trong `k8s/`, chưa chạy trên cluster), thí nghiệm, báo cáo

## Chạy trên Windows, không cần Docker

Cần Python 3.11 trở lên. Bấm đúp `scripts\chay-local.bat`, chờ cài thư viện, trình duyệt tự mở http://localhost:8000.
Cách này dùng SQLite thay PostgreSQL và không có nginx, chỉ để xem và sửa code.

## Chạy bằng Docker Compose

```bash
cp .env.example .env        # rồi điền POSTGRES_PASSWORD và JWT_SECRET
docker compose up --build --wait
```

Mở http://localhost:8080. Dừng: `docker compose down` (dữ liệu vẫn còn trong volume).

Tạo dữ liệu mẫu, tài khoản `demo@example.com` với mật khẩu bạn tự đặt:

```bash
docker compose exec -e DEMO_PASSWORD=mat-khau-ban-chon backend python -m app.seed
```

## Đẩy image lên Docker Hub bằng GitHub Actions

1. Docker Hub: **Account settings > Personal access tokens**, tạo token quyền Read & Write.
2. GitHub: **Settings > Secrets and variables > Actions**, thêm `DOCKERHUB_USERNAME` và `DOCKERHUB_TOKEN`.
3. Đánh dấu phiên bản: `git tag v1 && git push origin v1`.

Kết quả: `<tài khoản>/soviec-backend:v1` và `<tài khoản>/soviec-frontend:v1`. Không dùng tag `latest`.

## Kiểm thử backend

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Mặc định chạy với SQLite tạm. Đặt `TEST_DATABASE_URL` để chạy với PostgreSQL (mọi bảng trong database đó sẽ bị xoá).

## Biến môi trường của backend

| Biến | Bắt buộc | Ý nghĩa |
|---|---|---|
| `DATABASE_URL` | Có | Đường dẫn kết nối database |
| `JWT_SECRET` | Có | Khoá ký token, ít nhất 32 ký tự, mọi Pod dùng chung |
| `JWT_EXPIRE_MINUTES` | Không (480) | Thời hạn đăng nhập |
| `APP_TIMEZONE` | Không (Asia/Ho_Chi_Minh) | Múi giờ để tính quá hạn |
