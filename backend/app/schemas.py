"""Khuôn dữ liệu vào/ra của API. Pydantic tự kiểm tra và từ chối dữ liệu sai."""
from datetime import date, datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from .models import Priority, Status


def _check_password(value: str) -> str:
    # bcrypt chỉ xử lý được 72 byte; chữ có dấu chiếm nhiều byte hơn chữ thường.
    if len(value.encode()) > 72:
        raise ValueError("too long")
    return value


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
NewPassword = Annotated[str, Field(min_length=8), AfterValidator(_check_password)]


class RegisterIn(BaseModel):
    email: EmailStr
    full_name: Name
    password: NewPassword


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileIn(BaseModel):
    full_name: Name


class PasswordIn(BaseModel):
    current_password: str
    new_password: NewPassword


class TaskIn(BaseModel):
    title: Title
    description: str = Field(default="", max_length=5000)
    status: Status = Status.todo
    priority: Priority = Priority.medium
    due_date: date | None = None


class StatusIn(BaseModel):
    status: Status


class TaskOut(TaskIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None


class TaskPage(BaseModel):
    items: list[TaskOut]
    total: int
    page: int
    page_size: int


class StatsOut(BaseModel):
    today: date
    total: int
    done: int
    not_done: int
    todo: int
    in_progress: int
    overdue: int
    upcoming: list[TaskOut]  # việc chưa xong, quá hạn hoặc đến hạn trong 7 ngày
