# Sổ Việc: ứng dụng quản lý công việc trên cloud

Project môn Điện toán đám mây (Cloud Computing), giảng viên Tạ Quang Ngọc, Trường Đại học Việt Nhật. Người dùng tạo tài khoản, ghi công việc, đặt hạn và mức ưu tiên, lọc theo Chưa hoàn thành / Đã hoàn thành.

| Thành viên | Vai trò |
|---|---|
| Vũ Thị Phương Anh | Phát triển ứng dụng |
| Phan Thu An | Database và kiểm thử |
| Bùi Hữu Tưởng | Cloud/DevOps và tài liệu |

**Ứng dụng đang chạy:** https://task-management-production-58a1beed.up.railway.app (tài khoản demo: `demo@example.com`, mật khẩu gửi riêng cho giảng viên)

![Sơ đồ kiến trúc](docs/architecture.png)

| Phần | Công nghệ |
|---|---|
| Giao diện | HTML, CSS, JavaScript |
| API | Python 3.13, FastAPI, SQLAlchemy |
| Database | PostgreSQL |
| Cloud | Railway, vùng Singapore (chạy container, PostgreSQL, log, số liệu) |
| CI | GitHub Actions, Docker Hub |

## Chạy trên máy cá nhân

**Cách 1, không cần Docker (Windows):** cài Python 3.11 trở lên, bấm đúp `scripts\chay-local.bat`, mở http://localhost:8000. Cách này dùng SQLite.

**Cách 2, bằng Docker Compose:**

```bash
cp .env.example .env        # rồi điền các giá trị
docker compose up --build --wait
```

Mở http://localhost:8080. Dừng: `docker compose down` (dữ liệu vẫn còn).

## Build Docker image

```bash
docker build --build-arg APP_VERSION=v3 -t panhh/soviec:v3 .
docker run -p 8080:8080 -e DATABASE_URL=postgresql://... -e JWT_SECRET=... panhh/soviec:v3
```

GitHub Actions tự build và đẩy image lên Docker Hub khi gắn tag `v2`, `v3`... Cần hai secret `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`.

## Biến môi trường

| Biến | Bắt buộc | Ý nghĩa |
|---|---|---|
| `DATABASE_URL` | Có | Địa chỉ kết nối PostgreSQL |
| `JWT_SECRET` | Có | Khoá ký phiên đăng nhập, ít nhất 32 ký tự |
| `DEMO_PASSWORD` | Không | Có thì tạo tài khoản `demo@example.com` với mật khẩu này và 9 công việc mẫu |
| `JWT_EXPIRE_MINUTES` | Không (480) | Thời hạn đăng nhập |
| `APP_TIMEZONE` | Không (Asia/Ho_Chi_Minh) | Múi giờ để tính quá hạn |
| `PORT` | Không (8080) | Cổng, nền tảng cloud tự đặt |

## Triển khai lên Railway

1. Vào https://railway.com, đăng nhập bằng GitHub.
2. **New Project > Deploy from GitHub repo**, chọn repository này. Railway tự nhận ra `Dockerfile`.
3. Trong project, thêm **Database > PostgreSQL**.
4. Mở service ứng dụng, mục **Variables**, thêm:
   - `DATABASE_URL` = `${{Postgres.DATABASE_URL}}` (gõ đúng như vậy, Railway tự thay giá trị)
   - `JWT_SECRET` = chuỗi ngẫu nhiên
   - `DEMO_PASSWORD` = mật khẩu tự chọn, ít nhất 8 ký tự
5. **Settings > Regions** của cả hai service: Southeast Asia (Singapore), gần người dùng ở Việt Nam. **Settings > Healthcheck Path**: `/health`. **Settings > Networking > Generate Domain** để có địa chỉ công khai.
6. Bấm **Deploy**, xem log đến khi có dòng `Application startup complete`.

## Kiểm thử, log và giám sát

```bash
cd backend && pip install -r requirements-dev.txt && pytest
```

- Trạng thái: `<URL>/health`. Tài liệu API: `<URL>/api/docs`.
- Log: Railway > service ứng dụng > **Deployments > View logs**. Số liệu CPU, bộ nhớ, mạng: tab **Metrics**.
- Kiểm thử tải: `scripts\kiem-thu-tai.bat`. Kết quả các bài: [docs/test-results.md](docs/test-results.md).

## Sao lưu và khôi phục (Docker Compose)

```bash
docker compose exec -T db pg_dump -U task -Fc task > backup.dump
docker compose exec -T db pg_restore -U task -d task --clean --if-exists < backup.dump
```

## Xoá tài nguyên cloud sau khi chấm

Railway > project > **Settings > Danger > Delete Project**: xoá cả ứng dụng, database và ổ đĩa. Sau đó xoá token Docker Hub.

## Nguồn tham khảo

Font [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro) (giấy phép OFL, xem `frontend/fonts/LICENSE`). Mã nguồn được viết với sự hỗ trợ của Claude (Anthropic).
