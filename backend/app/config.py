"""Cấu hình đọc từ biến môi trường (file .env khi chạy trên máy, mục Variables trên Railway)."""
import socket
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Hai biến này KHÔNG có giá trị mặc định: thiếu thì ứng dụng dừng ngay khi khởi động,
    # tránh trường hợp chạy thật với một khoá bí mật ai cũng biết.
    database_url: str
    jwt_secret: str = Field(min_length=32)

    jwt_expire_minutes: int = 480
    app_version: str = "v3"
    # Container chạy theo giờ UTC, nên phải chỉ rõ múi giờ để tính "quá hạn" cho đúng.
    app_timezone: str = "Asia/Ho_Chi_Minh"
    # Thư mục giao diện; Dockerfile và scripts/chay_local.py đã đặt sẵn.
    frontend_dir: str | None = None
    # Có giá trị thì khi khởi động sẽ tạo tài khoản demo@example.com kèm công việc mẫu.
    demo_password: str | None = None

    @field_validator("database_url")
    @classmethod
    def use_psycopg3(cls, value: str) -> str:
        """Nền tảng cloud cấp địa chỉ dạng postgres:// hoặc postgresql://; SQLAlchemy cần biết dùng thư viện nào."""
        for prefix in ("postgres://", "postgresql://"):
            if value.startswith(prefix):
                return "postgresql+psycopg://" + value.removeprefix(prefix)
        return value

    @property
    def hostname(self) -> str:
        """Tên container đang chạy."""
        return socket.gethostname()


@lru_cache
def get_settings() -> Settings:
    return Settings()
