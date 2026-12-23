# Bản "slim" nhỏ gọn nhưng vẫn cài được thư viện PostgreSQL dựng sẵn.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv

# Chép requirements trước: khi chỉ sửa code, Docker dùng lại lớp cài thư viện nên build nhanh hơn.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Phiên bản được truyền lúc build: docker build --build-arg APP_VERSION=v2 ...
ARG APP_VERSION=v1
ENV APP_VERSION=$APP_VERSION

# Không chạy bằng root: container bị chiếm thì thiệt hại cũng ít hơn.
USER 10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
