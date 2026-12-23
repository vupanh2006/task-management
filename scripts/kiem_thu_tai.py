"""Kiểm thử tải: nhiều người dùng cùng xem danh sách công việc, tăng dần số người.

Cách dùng: python scripts/kiem_thu_tai.py https://dia-chi-website
Hỏi mật khẩu tài khoản demo khi chạy, hoặc đọc từ biến DEMO_PASSWORD. Chỉ đọc dữ liệu, không sửa gì.
"""
import getpass
import http.client
import json
import os
import sys
import threading
import time
from urllib.parse import urlsplit

SECONDS = 10
LEVELS = (1, 5, 10, 20)


def connect(url):
    kind = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    return kind(url.netloc, timeout=20)


def worker(url, headers, stop_at, results):
    conn = connect(url)
    while time.perf_counter() < stop_at:
        start = time.perf_counter()
        try:
            conn.request("GET", "/api/tasks", headers=headers)
            response = conn.getresponse()
            response.read()
            ok = response.status == 200
        except (OSError, http.client.HTTPException):
            ok, conn = False, connect(url)
        results.append((time.perf_counter() - start, ok))


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith("http"):
        sys.exit("Cách dùng: python scripts/kiem_thu_tai.py https://dia-chi-website")
    url = urlsplit(sys.argv[1])
    password = os.environ.get("DEMO_PASSWORD") or getpass.getpass("Mật khẩu demo@example.com: ")
    conn = connect(url)
    conn.request("POST", "/api/auth/login", json.dumps({"email": "demo@example.com", "password": password}),
                 {"Content-Type": "application/json"})
    response = conn.getresponse()
    data = json.loads(response.read() or b"{}")
    if response.status != 200:
        sys.exit(f"Không đăng nhập được: {data.get('detail', response.status)}")
    headers = {"Authorization": "Bearer " + data["access_token"]}

    print(f"Mỗi mức chạy {SECONDS} giây, GET /api/tasks\n")
    print("| Người dùng đồng thời | Request/giây | Trung vị (ms) | P95 (ms) | Lỗi |\n|---|---|---|---|---|")
    for users in LEVELS:
        results = []
        start = time.perf_counter()
        threads = [threading.Thread(target=worker, args=(url, headers, start + SECONDS, results)) for _ in range(users)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        elapsed = time.perf_counter() - start
        times = sorted(t for t, _ in results)
        errors = sum(not ok for _, ok in results)
        print(f"| {users} | {len(results) / elapsed:.1f} | {times[len(times) // 2] * 1000:.0f} "
              f"| {times[int(len(times) * .95)] * 1000:.0f} | {errors}/{len(results)} |", flush=True)


main()
