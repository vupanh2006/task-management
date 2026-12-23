# Bản nginx chạy bằng user thường (không phải root), nghe cổng 8080.
FROM nginxinc/nginx-unprivileged:1.28-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html favicon.svg /usr/share/nginx/html/
COPY css /usr/share/nginx/html/css
COPY js /usr/share/nginx/html/js
COPY fonts /usr/share/nginx/html/fonts

# Ghi phiên bản vào version.json để giao diện hiển thị (bằng chứng khi update/rollback).
ARG APP_VERSION=v1
USER root
RUN echo "{\"version\": \"$APP_VERSION\"}" > /usr/share/nginx/html/version.json
USER 101

EXPOSE 8080
