"""Gắn tag phiên bản (v1, v2...) và đẩy lên GitHub. GitHub Actions sẽ build rồi đưa image lên Docker Hub."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        sys.exit(f"LỖI khi chạy: git {' '.join(args)}\n{r.stderr or r.stdout}")
    return r.stdout.strip()


tag = (sys.argv[1] if len(sys.argv) > 1 else input("Nhập phiên bản muốn tạo, ví dụ v1: ")).strip()
if not re.fullmatch(r"v[0-9]+", tag):
    sys.exit("Phiên bản phải có dạng v1, v2, v3...")
if git("status", "--porcelain"):
    sys.exit("Có thay đổi chưa đẩy lên. Hãy chạy dua-len-github trước.")
git("fetch", "origin", "--tags")
if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
    sys.exit("Code trên máy khác với GitHub. Hãy chạy dua-len-github trước.")
if tag in git("tag").split():
    # Một phiên bản đã phát hành thì không được đổi nội dung, nếu không rollback sẽ sai.
    sys.exit(f"{tag} đã có rồi. Hãy chọn số tiếp theo.")
git("tag", tag)
if subprocess.run(["git", "push", "origin", tag], cwd=ROOT).returncode:
    git("tag", "-d", tag)
    sys.exit("CHƯA ĐẨY ĐƯỢC. Chụp màn hình này gửi cho Claude.")
print(f"\nXONG. GitHub đang tạo image {tag}: https://github.com/vupanh2006/task-management/actions")
