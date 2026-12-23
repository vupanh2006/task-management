"""Băm mật khẩu, tạo và kiểm tra JWT."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from .models import User

ALGORITHM = "HS256"
bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    raw = password.encode()
    return len(raw) <= 72 and bcrypt.checkpw(raw, hashed.encode())


def create_token(user_id: int) -> str:
    """JWT được ký bằng JWT_SECRET. Mọi Pod backend dùng chung khoá này (từ Secret),
    nên Pod nào cũng kiểm tra được token do Pod khác cấp."""
    s = get_settings()
    expires = datetime.now(timezone.utc) + timedelta(minutes=s.jwt_expire_minutes)
    return jwt.encode({"sub": str(user_id), "exp": expires}, s.jwt_secret, algorithm=ALGORITHM)


def current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)
) -> User:
    """Dependency: chỉ cho qua nếu request có token hợp lệ."""
    error = HTTPException(401, "Phiên đăng nhập đã hết hạn. Hãy đăng nhập lại.")
    if cred is None:
        raise error
    try:
        payload = jwt.decode(cred.credentials, get_settings().jwt_secret, algorithms=[ALGORITHM],
                             options={"require": ["exp", "sub"]})
        user = db.get(User, int(payload["sub"]))
    except (jwt.PyJWTError, ValueError):
        raise error
    if user is None:
        raise error
    return user
