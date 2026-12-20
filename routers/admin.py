from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session
from dependencies import get_current_admin
from models import Task, User
from schemas_auth import AdminUserResponse

router = APIRouter(
    prefix="/admin",
    tags=["administration"]
)


@router.get("/users", response_model=list[AdminUserResponse])
async def get_users_with_task_counts(
    db: AsyncSession = Depends(get_async_session),
    current_admin: User = Depends(get_current_admin)
) -> list[AdminUserResponse]:
    result = await db.execute(
        select(User, func.count(Task.id))
        .outerjoin(Task, Task.user_id == User.id)
        .group_by(User.id)
    )

    return [
        AdminUserResponse(
            id=user.id,
            nickname=user.nickname,
            email=user.email,
            role=user.role.value,
            task_count=task_count
        )
        for user, task_count in result.all()
    ]
