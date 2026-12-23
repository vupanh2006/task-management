from datetime import date, datetime, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import Priority, Status, Task, User, utcnow
from ..schemas import StatsOut, StatusIn, TaskIn, TaskOut, TaskPage
from ..security import current_user

router = APIRouter(prefix="/api/tasks", tags=["Công việc"])

PRIORITY_ORDER = case({Priority.high: 0, Priority.medium: 1, Priority.low: 2}, value=Task.priority)
IS_DONE = case((Task.status == Status.done, 1), else_=0)
SORTS = {
    # Việc đã xong xếp sau cùng, việc không có hạn xếp sau việc có hạn.
    "due": (IS_DONE, Task.due_date.is_(None), Task.due_date, PRIORITY_ORDER, Task.id),
    "priority": (IS_DONE, PRIORITY_ORDER, Task.due_date.is_(None), Task.due_date, Task.id),
    "newest": (Task.id.desc(),),
}


def today() -> date:
    return datetime.now(ZoneInfo(get_settings().app_timezone)).date()


def get_own_task(task_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> Task:
    """Chỉ trả về công việc của chính người đang đăng nhập."""
    task = db.get(Task, task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(404, "Không tìm thấy công việc này.")
    return task


def set_status(task: Task, status: Status) -> None:
    if status == Status.done and task.status != Status.done:
        task.completed_at = utcnow()
    elif status != Status.done:
        task.completed_at = None
    task.status = status


@router.get("", response_model=TaskPage)
def list_tasks(
    q: str = Query("", max_length=200, description="Tìm trong tên và mô tả"),
    status: Status | Literal["not_done"] | None = Query(None, description="not_done: mọi việc chưa hoàn thành"),
    priority: Priority | None = None,
    sort: Literal["due", "priority", "newest"] = "due",
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    query = select(Task).where(Task.owner_id == user.id)
    if q.strip():
        # autoescape: ký tự % và _ người dùng gõ được hiểu là chữ thường.
        text = q.strip()
        query = query.where(or_(Task.title.icontains(text, autoescape=True),
                                Task.description.icontains(text, autoescape=True)))
    if status == "not_done":
        query = query.where(Task.status != Status.done)
    elif status:
        query = query.where(Task.status == status)
    if priority:
        query = query.where(Task.priority == priority)

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(query.order_by(*SORTS[sort]).offset((page - 1) * page_size).limit(page_size)).all()
    return TaskPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/stats", response_model=StatsOut)
def stats(user: User = Depends(current_user), db: Session = Depends(get_db)):
    now = today()
    mine = Task.owner_id == user.id
    counts = dict(db.execute(select(Task.status, func.count()).where(mine).group_by(Task.status)).all())
    todo, doing, done = (counts.get(s, 0) for s in (Status.todo, Status.in_progress, Status.done))
    open_tasks = select(Task).where(mine, Task.status != Status.done)
    overdue = db.scalar(select(func.count()).select_from(open_tasks.where(Task.due_date < now).subquery()))
    upcoming = db.scalars(
        open_tasks.where(Task.due_date <= now + timedelta(days=6)).order_by(*SORTS["due"]).limit(100)
    ).all()
    return StatsOut(today=now, total=todo + doing + done, done=done, not_done=todo + doing,
                    todo=todo, in_progress=doing, overdue=overdue, upcoming=upcoming)


@router.post("", response_model=TaskOut, status_code=201)
def create_task(data: TaskIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = Task(owner_id=user.id, **data.model_dump(exclude={"status"}), status=Status.todo)
    set_status(task, data.status)
    db.add(task)
    db.commit()
    return task


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task: Task = Depends(get_own_task)):
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(data: TaskIn, task: Task = Depends(get_own_task), db: Session = Depends(get_db)):
    for field, value in data.model_dump(exclude={"status"}).items():
        setattr(task, field, value)
    set_status(task, data.status)
    db.commit()
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
def change_status(data: StatusIn, task: Task = Depends(get_own_task), db: Session = Depends(get_db)):
    set_status(task, data.status)
    db.commit()
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task: Task = Depends(get_own_task), db: Session = Depends(get_db)):
    db.delete(task)
    db.commit()
