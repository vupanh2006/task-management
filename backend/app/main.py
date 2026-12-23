"""Điểm khởi động của Backend API. Tài liệu API tự sinh tại /api/docs."""
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db, init_db
from .routers import auth, tasks
from .seed import seed_demo

settings = get_settings()
log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    if settings.demo_password:
        seed_demo(settings.demo_password)
    yield


app = FastAPI(title="Task Management API", version=settings.app_version, lifespan=lifespan,
              docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)
app.include_router(auth.router)
app.include_router(tasks.router)

FIELD_NAMES = {
    "email": "Email", "full_name": "Họ tên", "password": "Mật khẩu", "new_password": "Mật khẩu mới",
    "title": "Tên công việc", "description": "Mô tả", "status": "Trạng thái",
    "priority": "Mức ưu tiên", "due_date": "Hạn hoàn thành",
}


@app.exception_handler(RequestValidationError)
def validation_error(_: Request, exc: RequestValidationError):
    """Đổi lỗi kiểm tra dữ liệu sang một câu tiếng Việt để giao diện hiển thị được ngay."""
    fields = dict.fromkeys(str(e["loc"][-1]) for e in exc.errors())
    names = ", ".join(FIELD_NAMES.get(f, f) for f in fields)
    log.warning("Dữ liệu không hợp lệ: %s", names)
    return JSONResponse({"detail": f"Dữ liệu chưa hợp lệ, hãy kiểm tra lại: {names}."}, status_code=422)


@app.exception_handler(OperationalError)
def database_error(_: Request, exc: OperationalError):
    """Mất kết nối database: báo lỗi rõ ràng thay vì để ứng dụng dừng."""
    log.error("Lỗi database: %s", exc.orig)
    return JSONResponse({"detail": "Chưa kết nối được database. Thử lại sau ít phút."}, status_code=503)


CSP = "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
# Trang tài liệu API (Swagger) tải script từ CDN nên cần quy tắc riêng.
CSP_DOCS = "default-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fastapi.tiangolo.com data:"


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = CSP_DOCS if request.url.path == "/api/docs" else CSP
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    # Trình duyệt luôn hỏi lại xem file có đổi không: triển khai bản mới xong, tải lại trang là thấy ngay.
    response.headers["Cache-Control"] = "no-cache"
    return response


@app.get("/health", tags=["Hệ thống"])
def health(db: Session = Depends(get_db)):
    """Trạng thái ứng dụng: 200 khi ứng dụng và database đều hoạt động, 503 khi mất database."""
    try:
        db.execute(text("SELECT 1"))
        ok = True
    except SQLAlchemyError:
        ok = False
    body = {"status": "ok" if ok else "error", "database": "ok" if ok else "error", "version": settings.app_version}
    return JSONResponse(body, status_code=200 if ok else 503)


@app.get("/api/info", tags=["Hệ thống"])
def info():
    """Phiên bản và tên container đang trả lời."""
    return {"version": settings.app_version, "host": settings.hostname}


# Khai báo sau cùng: đường dẫn nào không thuộc API thì tìm trong thư mục giao diện.
if settings.frontend_dir:
    app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True))
