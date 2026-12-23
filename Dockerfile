# Một image chứa cả giao diện (frontend/) và API (backend/).
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv

# Chép requirements trước: khi chỉ sửa code, Docker dùng lại lớp cài thư viện nên build nhanh hơn.
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY frontend ./frontend

# docker build --build-arg APP_VERSION=v3 ... để ghi số phiên bản khác.
ARG APP_VERSION=v3
ENV APP_VERSION=$APP_VERSION FRONTEND_DIR=/srv/frontend

# Không chạy bằng root: container bị chiếm thì thiệt hại cũng ít hơn.
USER 10001
EXPOSE 8080
# Nền tảng cloud chọn cổng qua biến PORT; không có thì dùng 8080.
# proxy-headers: ghi đúng địa chỉ người truy cập vào log khi đứng sau bộ định tuyến của cloud.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080} --proxy-headers --forwarded-allow-ips='*'"]
