"""Kết nối cơ sở dữ liệu."""
import logging
import time

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import get_settings

log = logging.getLogger("uvicorn.error")
url = get_settings().database_url
is_sqlite = url.startswith("sqlite")

# pool_pre_ping: thử kết nối trước khi dùng, nhờ vậy backend tự hồi phục khi Pod database khởi động lại.
engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if is_sqlite else {"connect_timeout": 3},
)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Mỗi request dùng một phiên làm việc riêng và luôn được đóng lại."""
    with SessionLocal() as db:
        yield db


def init_db(retries: int = 20, delay: float = 3) -> None:
    """Chờ database sẵn sàng rồi tạo bảng nếu chưa có."""
    from . import models  # noqa: F401  (nạp model để Base biết các bảng)

    for attempt in range(1, retries + 1):
        try:
            with engine.begin() as conn:
                if not is_sqlite:
                    # Nhiều Pod backend khởi động cùng lúc có thể cùng tạo bảng và báo lỗi.
                    # Khoá này buộc chúng lần lượt; tự nhả khi giao dịch kết thúc.
                    conn.execute(text("SELECT pg_advisory_xact_lock(20261223)"))
                Base.metadata.create_all(conn)
            return
        except OperationalError:
            if attempt == retries:
                raise
            log.warning("Database chưa sẵn sàng (lần %s/%s), thử lại sau %ss", attempt, retries, delay)
            time.sleep(delay)
