"""Dữ liệu mẫu để giảng viên kiểm thử. Bật bằng biến môi trường DEMO_PASSWORD.

Tài khoản: demo@example.com. Khởi động lại không tạo trùng.
"""
from datetime import timedelta

from sqlalchemy import select

from .database import SessionLocal
from .models import Priority, Status, Task, User, utcnow
from .routers.tasks import today
from .security import hash_password, verify_password

EMAIL = "demo@example.com"
SAMPLES = [  # (tên, mô tả, trạng thái, ưu tiên, hạn tính từ hôm nay)
    ("Viết Dockerfile", "Chạy bằng user thường, không dùng root.", "done", "high", -3),
    ("Vẽ sơ đồ kiến trúc", "Trình duyệt, ứng dụng, database.", "todo", "medium", -1),
    ("Thiết kế trang Tổng quan", "", "in_progress", "high", 0),
    ("Viết kiểm thử cho API", "Đăng nhập, lọc, phân quyền.", "in_progress", "medium", 1),
    ("Đẩy image lên Docker Hub", "Không dùng tag latest.", "todo", "high", 1),
    ("Ước tính chi phí một tháng", "Ghi rõ các giả định.", "todo", "low", 3),
    ("Quay video demo 5–7 phút", "Mỗi người nói phần mình phụ trách.", "todo", "medium", 5),
    ("Chọn đề tài và chia việc", "", "done", "medium", -7),
    ("Sao lưu ảnh chụp kết quả", "", "todo", "low", None),
]


def seed_demo(password: str) -> None:
    """Tạo tài khoản demo nếu chưa có; có rồi thì chỉ đặt lại mật khẩu theo biến môi trường."""
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == EMAIL))
        if user:
            if not verify_password(password, user.password_hash):
                user.password_hash = hash_password(password)
                db.commit()
            return
        user = User(email=EMAIL, full_name="Tài khoản demo", password_hash=hash_password(password))
        for title, desc, status, priority, days in SAMPLES:
            user.tasks.append(Task(
                title=title, description=desc, status=Status(status), priority=Priority(priority),
                due_date=None if days is None else today() + timedelta(days=days),
                completed_at=utcnow() if status == "done" else None))
        db.add(user)
        db.commit()
