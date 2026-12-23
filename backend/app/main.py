"""Điểm khởi động của Backend API. Tài liệu API tự sinh tại /api/docs."""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db, init_db
from .routers import auth, tasks

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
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
    return JSONResponse({"detail": f"Dữ liệu chưa hợp lệ, hãy kiểm tra lại: {names}."}, status_code=422)


@app.get("/api/health", tags=["Hệ thống"])
def health():
    """Tiến trình còn sống (livenessProbe). Không hỏi database: database lỗi thì khởi động lại backend cũng vô ích."""
    return {"status": "ok"}


@app.get("/api/ready", tags=["Hệ thống"])
def ready(db: Session = Depends(get_db)):
    """Sẵn sàng nhận request (readinessProbe): phải kết nối được database."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(503, "Chưa kết nối được database.")
    return {"status": "ready"}


@app.get("/api/info", tags=["Hệ thống"])
def info():
    """Phiên bản và tên Pod đang trả lời: dùng để chứng minh cân bằng tải, update và rollback."""
    return {"version": settings.app_version, "pod": settings.hostname}


# Chỉ bật khi chạy trên máy cá nhân. Trong Docker/Kubernetes, frontend là container nginx riêng.
if settings.frontend_dir:
    app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True))
