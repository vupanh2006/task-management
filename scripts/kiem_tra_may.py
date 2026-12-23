"""Ghi lại phiên bản các công cụ trên máy vào docs/ket-qua-kiem-tra-may.txt. Chỉ đọc, không thay đổi gì."""
import platform
import shutil
import subprocess
from pathlib import Path

COMMANDS = {
    "Python": ["python", "--version"], "Python launcher": ["py", "-0"], "Git": ["git", "--version"],
    "Docker": ["docker", "--version"], "WSL": ["wsl", "--status"], "SSH": ["ssh", "-V"],
    "kubectl": ["kubectl", "version", "--client"], "winget": ["winget", "--version"],
}
lines = [f"Hệ điều hành: {platform.platform()}",
         f"Ổ đĩa còn trống: {shutil.disk_usage(Path.home()).free / 1e9:.0f} GB"]
for name, command in COMMANDS.items():
    path = shutil.which(command[0])
    if not path:
        lines.append(f"{name}: CHƯA CÓ")
        continue
    try:
        r = subprocess.run([path, *command[1:]], capture_output=True, timeout=30)
        raw = r.stdout or r.stderr
        text = raw.decode("utf-16-le" if b"\0" in raw else "utf-8", "replace")  # wsl.exe in ra UTF-16
        lines.append(f"{name}: {' | '.join(s.strip() for s in text.strip().splitlines() if s.strip())}")
    except (OSError, subprocess.TimeoutExpired) as err:
        lines.append(f"{name}: có nhưng không chạy được ({err})")

out = Path(__file__).resolve().parent.parent / "docs" / "ket-qua-kiem-tra-may.txt"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines), f"\nĐã ghi vào {out}")
