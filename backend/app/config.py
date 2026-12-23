"""Cấu hình đọc từ biến môi trường (Docker Compose, ConfigMap/Secret của Kubernetes)."""
import socket
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Hai biến này KHÔNG có giá trị mặc định: thiếu thì ứng dụng dừng ngay khi khởi động,
    # tránh trường hợp chạy thật với một khoá bí mật ai cũng biết.
    database_url: str
    jwt_secret: str = Field(min_length=32)

    jwt_expire_minutes: int = 480
    app_version: str = "v1"
    # Container chạy theo giờ UTC, nên phải chỉ rõ múi giờ để tính "quá hạn" cho đúng.
    app_timezone: str = "Asia/Ho_Chi_Minh"
    # Chỉ dùng khi chạy trên máy cá nhân không có Docker/nginx (xem scripts/chay-local.bat).
    frontend_dir: str | None = None

    @property
    def hostname(self) -> str:
        """Trong Kubernetes, hostname chính là tên Pod."""
        return socket.gethostname()


@lru_cache
def get_settings() -> Settings:
    return Settings()
