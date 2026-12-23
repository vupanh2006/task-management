from datetime import timedelta

import jwt
import pytest
from sqlalchemy.exc import OperationalError

from app.config import Settings
from app.database import get_db
from app.main import app
from app.routers.tasks import today
from app.seed import seed_demo


def day(offset):
    return (today() + timedelta(days=offset)).isoformat()


# ---------- Tài khoản ----------

def test_register_login_and_profile(client, signup):
    signup("An@Example.com")
    assert client.post("/api/auth/login", json={"email": "an@example.com", "password": "sai"}).status_code == 401
    r = client.post("/api/auth/login", json={"email": "AN@example.com", "password": "matkhau123"})
    assert r.status_code == 200
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    assert "password" not in r.text
    assert client.put("/api/me", json={"full_name": " Bình "}, headers=h).json()["full_name"] == "Bình"
    assert client.get("/api/me", headers=h).json()["full_name"] == "Bình"


def test_duplicate_email(client, signup):
    signup()
    r = client.post("/api/auth/register", json={"email": "AN@example.com", "full_name": "X", "password": "matkhau123"})
    assert r.status_code == 409


@pytest.mark.parametrize("patch", [
    {"email": "khong-phai-email"}, {"password": "ngan"}, {"password": "ấ" * 40}, {"full_name": "   "}])
def test_register_rejects_bad_input(client, patch):
    data = {"email": "a@example.com", "full_name": "A", "password": "matkhau123"} | patch
    r = client.post("/api/auth/register", json=data)
    assert r.status_code == 422 and isinstance(r.json()["detail"], str)


def test_change_password(client, signup):
    h = signup()
    body = {"current_password": "sai", "new_password": "matkhaumoi1"}
    assert client.put("/api/me/password", json=body, headers=h).status_code == 400
    body["current_password"] = "matkhau123"
    assert client.put("/api/me/password", json=body, headers=h).status_code == 204
    login = lambda p: client.post("/api/auth/login", json={"email": "an@example.com", "password": p}).status_code
    assert (login("matkhau123"), login("matkhaumoi1")) == (401, 200)


def test_requires_valid_token(client, signup):
    signup()
    assert client.get("/api/tasks").status_code == 401
    forged = jwt.encode({"sub": "1", "exp": 9999999999}, "x" * 40, algorithm="HS256")
    assert client.get("/api/tasks", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


# ---------- Công việc ----------

def test_task_lifecycle(client, signup):
    h = signup()
    t = client.post("/api/tasks", json={"title": "Viết báo cáo"}, headers=h)
    assert t.status_code == 201
    t = t.json()
    assert (t["status"], t["priority"], t["completed_at"]) == ("todo", "medium", None)
    url = f"/api/tasks/{t['id']}"

    done = client.patch(url + "/status", json={"status": "done"}, headers=h).json()
    assert done["status"] == "done" and done["completed_at"]
    edited = client.put(url, json={"title": "Sửa", "status": "in_progress", "priority": "high", "due_date": day(2)}, headers=h).json()
    assert (edited["title"], edited["completed_at"], edited["due_date"]) == ("Sửa", None, day(2))

    assert client.delete(url, headers=h).status_code == 204
    assert client.get(url, headers=h).status_code == 404


def test_cannot_touch_other_users_task(client, signup):
    a, b = signup("a@example.com"), signup("b@example.com")
    url = f"/api/tasks/{client.post('/api/tasks', json={'title': 'Riêng tư'}, headers=a).json()['id']}"
    assert client.get(url, headers=b).status_code == 404
    assert client.put(url, json={"title": "x"}, headers=b).status_code == 404
    assert client.patch(url + "/status", json={"status": "done"}, headers=b).status_code == 404
    assert client.delete(url, headers=b).status_code == 404
    assert client.get("/api/tasks", headers=b).json()["total"] == 0


def test_search_filter_sort_and_paging(client, signup):
    h = signup()
    rows = [("Học Docker", "todo", "low", 5), ("Học Kubernetes", "done", "high", 1),
            ("Đạt 100% điểm", "todo", "high", None), ("Mua sách", "in_progress", "medium", 2)]
    for title, status, priority, d in rows:
        client.post("/api/tasks", headers=h, json={"title": title, "status": status, "priority": priority,
                                                   "due_date": None if d is None else day(d)})

    def titles(**params):
        return [t["title"] for t in client.get("/api/tasks", params=params, headers=h).json()["items"]]

    assert titles(q="docker") == ["Học Docker"]
    assert titles(q="100%") == ["Đạt 100% điểm"]
    assert titles(q="%") == ["Đạt 100% điểm"]
    assert titles(status="todo", priority="high") == ["Đạt 100% điểm"]
    assert titles(status="not_done") == ["Mua sách", "Học Docker", "Đạt 100% điểm"]
    assert titles(status="done") == ["Học Kubernetes"]
    assert titles() == ["Mua sách", "Học Docker", "Đạt 100% điểm", "Học Kubernetes"]
    assert titles(sort="priority") == ["Đạt 100% điểm", "Mua sách", "Học Docker", "Học Kubernetes"]
    assert titles(page=2, page_size=3) == ["Học Kubernetes"]
    assert client.get("/api/tasks", params={"status": "sai"}, headers=h).status_code == 422


def test_stats(client, signup):
    h = signup()
    for status, d in [("todo", -1), ("done", -1), ("in_progress", 0), ("todo", 6), ("todo", 7), ("todo", None)]:
        client.post("/api/tasks", headers=h, json={"title": "x", "status": status, "due_date": None if d is None else day(d)})
    s = client.get("/api/tasks/stats", headers=h).json()
    assert (s["total"], s["done"], s["not_done"], s["todo"], s["in_progress"], s["overdue"]) == (6, 1, 5, 4, 1, 1)
    assert [t["due_date"] for t in s["upcoming"]] == [day(-1), day(0), day(6)]


def test_health_and_info(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok" and r.json()["database"] == "ok"
    assert client.get("/api/info").json()["version"]


def test_database_down_is_reported_not_crashed(client):
    def broken():
        class Broken:
            def execute(self, *_):
                raise OperationalError("SELECT 1", {}, Exception("mất kết nối"))
            scalar = execute
        yield Broken()
    app.dependency_overrides[get_db] = broken
    try:
        assert client.get("/health").status_code == 503
        r = client.post("/api/auth/login", json={"email": "a@example.com", "password": "x"})
        assert r.status_code == 503 and "database" in r.json()["detail"]
    finally:
        app.dependency_overrides.clear()
    assert client.get("/health").status_code == 200


def test_demo_account_is_seeded_once(client):
    seed_demo("matkhaudemo1")
    seed_demo("matkhaudemo2")
    login = lambda p: client.post("/api/auth/login", json={"email": "demo@example.com", "password": p})
    assert login("matkhaudemo1").status_code == 401
    h = {"Authorization": f"Bearer {login('matkhaudemo2').json()['access_token']}"}
    assert client.get("/api/tasks/stats", headers=h).json()["total"] == 9


@pytest.mark.parametrize("url", ["postgres://u:p@h/d", "postgresql://u:p@h/d", "postgresql+psycopg://u:p@h/d"])
def test_cloud_database_url_is_normalised(url):
    assert Settings(database_url=url, jwt_secret="x" * 32).database_url == "postgresql+psycopg://u:p@h/d"
