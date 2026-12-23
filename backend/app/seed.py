"""Tạo tài khoản và công việc mẫu để demo.

Chạy:  DEMO_PASSWORD=... python -m app.seed
Tài khoản: demo@example.com. Chạy lại không tạo trùng.
"""
import os
from datetime import timedelta

from sqlalchemy import select

from .database import SessionLocal, init_db
from .models import Priority, Status, Task, User, utcnow
from .routers.tasks import today
from .security import hash_password

EMAIL = "demo@example.com"
SAMPLES = [  # (tên, mô tả, trạng thái, ưu tiên, hạn tính từ hôm nay)
    ("Viết Dockerfile cho backend", "Chạy bằng user thường, không dùng root.", "done", "high", -3),
    ("Vẽ sơ đồ cluster", "1 control plane, 2 worker.", "todo", "medium", -1),
    ("Thiết kế trang Tổng quan", "", "in_progress", "high", 0),
    ("Viết kiểm thử cho API", "Đăng nhập, lọc, phân quyền.", "in_progress", "medium", 1),
    ("Đẩy image v1 lên Docker Hub", "Không dùng tag latest.", "todo", "high", 1),
    ("Đọc tài liệu kubeadm", "", "todo", "low", 3),
    ("Tập thuyết trình 8–10 phút", "Mỗi người nói phần mình phụ trách.", "todo", "medium", 5),
    ("Chọn đề tài và chia việc", "", "done", "medium", -7),
    ("Sao lưu ảnh chụp kết quả", "", "todo", "low", None),
]


def main() -> None:
    password = os.environ["DEMO_PASSWORD"]
    init_db()
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == EMAIL)):
            print("Tài khoản demo đã có, bỏ qua.")
            return
        user = User(email=EMAIL, full_name="Tài khoản demo", password_hash=hash_password(password))
        for title, desc, status, priority, days in SAMPLES:
            user.tasks.append(Task(
                title=title, description=desc, status=Status(status), priority=Priority(priority),
                due_date=None if days is None else today() + timedelta(days=days),
                completed_at=utcnow() if status == "done" else None))
        db.add(user)
        db.commit()
        print(f"Đã tạo {EMAIL} với {len(SAMPLES)} công việc mẫu.")


if __name__ == "__main__":
    main()
