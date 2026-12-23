"""Lưu mọi thay đổi vào Git rồi đẩy nhánh main lên GitHub."""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REMOTE = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/vupanh2006/task-management.git"
# Những file không bao giờ được đưa lên GitHub (.gitignore đã chặn, đây là lớp kiểm tra thứ hai).
FORBIDDEN = (".env", ".env.local", "secret.yaml", "local.db")


def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        sys.exit(f"LỖI khi chạy: git {' '.join(args)}\n{r.stderr or r.stdout}")
    return r.stdout.strip()


if not shutil.which("git"):
    sys.exit("LỖI: máy chưa có Git.")
if not (ROOT / ".git").exists():
    print("Tạo kho Git trong thư mục dự án...")
    git("init", "-b", "main")
if not git("config", "user.name", check=False):
    git("config", "user.name", "vupanh2006")
if not git("config", "user.email", check=False):
    # Địa chỉ ẩn danh, để không lộ email thật trong lịch sử công khai.
    git("config", "user.email", "vupanh2006@users.noreply.github.com")

git("add", "-A")
files = git("diff", "--cached", "--name-only").splitlines()
bad = [f for f in git("ls-files").splitlines() if Path(f).name in FORBIDDEN]
if bad:
    git("reset", check=False)
    sys.exit("DỪNG LẠI, có file bí mật: " + ", ".join(bad))
if files:
    git("commit", "-m", "Website quản lý công việc: frontend, backend, Docker, CI" if len(files) > 30 else "Cập nhật dự án")
    print(f"Đã lưu {len(files)} file vào Git.")
else:
    print("Không có thay đổi mới.")

if "origin" in git("remote").split():
    git("remote", "set-url", "origin", REMOTE)
else:
    git("remote", "add", "origin", REMOTE)

print("Đang đẩy lên GitHub. Nếu hiện cửa sổ đăng nhập, chọn 'Sign in with your browser'.\n", flush=True)
# Không giấu kết quả lệnh này, để thấy yêu cầu đăng nhập nếu có.
if subprocess.run(["git", "push", "-u", "origin", "main"], cwd=ROOT).returncode:
    sys.exit("\nCHƯA ĐẨY ĐƯỢC. Chụp màn hình này gửi cho Claude.")
print("\nXONG. Xem tại:", REMOTE.removesuffix(".git"))
