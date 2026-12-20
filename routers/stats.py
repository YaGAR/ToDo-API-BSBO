from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Task, User, UserRole
from database import get_async_session
from schemas import TaskDeadlineResponse
from dependencies import get_current_user

router = APIRouter(
    prefix="/stats",
    tags=["statistics"]
)

@router.get("/", response_model=dict)
async def get_tasks_stats(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> dict:
    query = select(Task)
    if current_user.role != UserRole.ADMIN:
        query = query.where(Task.user_id == current_user.id)

    result = await db.execute(query)
    tasks = result.scalars().all()
    total_tasks = len(tasks)
    by_quadrant = {"Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0}
    by_status = {"completed": 0, "pending": 0}

    for task in tasks:
        if task.quadrant in by_quadrant:
            by_quadrant[task.quadrant] += 1
        if task.completed:
            by_status["completed"] += 1
        else:
            by_status["pending"] += 1

    return {
    "total_tasks": total_tasks,
    "by_quadrant": by_quadrant,
    "by_status": by_status
    }

@router.get(
    "/deadlines",
    response_model=list[TaskDeadlineResponse]
)
async def get_deadline_stats(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
):
    # Получаем все невыполненные задачи
    query = select(Task).where(Task.completed.is_(False))
    if current_user.role != UserRole.ADMIN:
        query = query.where(Task.user_id == current_user.id)

    result = await db.execute(
        query.order_by(Task.deadline_at.asc())
    )

    tasks = result.scalars().all()

    return tasks