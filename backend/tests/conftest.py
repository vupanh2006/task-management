"""Kiểm thử chạy trên database trong biến TEST_DATABASE_URL (mặc định: SQLite tạm).
Cảnh báo: mọi bảng trong database đó bị xoá trước mỗi bài kiểm thử."""
import os
import tempfile

os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{tempfile.mkdtemp()}/test.db")
os.environ["JWT_SECRET"] = "khoa-chi-dung-cho-kiem-thu-0123456789"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def signup(client):
    def _signup(email="an@example.com"):
        r = client.post("/api/auth/register", json={"email": email, "full_name": "An", "password": "matkhau123"})
        assert r.status_code == 201, r.text
        return {"Authorization": f"Bearer {r.json()['access_token']}"}
    return _signup
