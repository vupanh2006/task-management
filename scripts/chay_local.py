"""Chạy website trên máy cá nhân, KHÔNG cần Docker hay PostgreSQL.

Dùng SQLite (một file) thay PostgreSQL và để backend phục vụ luôn giao diện.
Chỉ để xem và sửa code; bản nộp dùng nginx + PostgreSQL trong container.
"""
import os
import secrets
import subprocess
import sys
import threading
import venv
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
VENV = BACKEND / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
SECRET = BACKEND / ".env.local"  # đã có trong .gitignore
PORT = "8000"

if sys.version_info < (3, 11):
    sys.exit("Cần Python 3.11 trở lên. Bản đang dùng: " + sys.version.split()[0])

if not PYTHON.exists():
    print("Tạo môi trường Python riêng cho dự án...", flush=True)
    venv.create(VENV, with_pip=True)
print("Cài thư viện (lần đầu mất vài phút)...", flush=True)
subprocess.check_call([PYTHON, "-m", "pip", "install", "-q", "--disable-pip-version-check",
                       "-r", BACKEND / "requirements.txt"])

if not SECRET.exists():
    SECRET.write_text(secrets.token_hex(32))

env = os.environ | {
    "DATABASE_URL": f"sqlite:///{(BACKEND / 'local.db').as_posix()}",
    "JWT_SECRET": SECRET.read_text().strip(),
    "FRONTEND_DIR": str(ROOT / "frontend"),
}
url = f"http://localhost:{PORT}"
print(f"\nWebsite: {url}\nTài liệu API: {url}/api/docs\nBấm Ctrl+C để dừng.\n", flush=True)
if "--khong-mo-trinh-duyet" not in sys.argv:
    threading.Timer(4, webbrowser.open, [url]).start()
try:
    subprocess.call([PYTHON, "-m", "uvicorn", "app.main:app", "--port", PORT], cwd=BACKEND, env=env)
except KeyboardInterrupt:
    pass
