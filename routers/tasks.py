from fastapi import HTTPException, Query, APIRouter, status, Response, Depends
from typing import List
from datetime import date, datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import TaskCreate, TaskUpdate, TaskResponse
from database import get_async_session
from models import Task, User, UserRole
from dependencies import get_current_user

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={404: {"description": "Not found"}},
)

def _visible_tasks_query(current_user: User):
    query = select(Task)
    if current_user.role != UserRole.ADMIN:
        query = query.where(Task.user_id == current_user.id)
    return query

#@router.get("", response_model=List[TaskResponse])
#async def get_all_tasks(
    #db: AsyncSession = Depends(get_async_session)) -> List[TaskResponse]:
    #result = await db.execute(select(Task))
    #tasks = result.scalars().all()
    #return tasks 

@router.get("", response_model=List[TaskResponse])
async def get_all_tasks(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> List[TaskResponse]:
    result = await db.execute(_visible_tasks_query(current_user))
    tasks = result.scalars().all()

    return [TaskResponse.model_validate(task) for task in tasks]

@router.get("/quadrant/{quadrant}",
    response_model=List[TaskResponse])
async def get_tasks_by_quadrant(
    quadrant: str,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> List[TaskResponse]:
    if quadrant not in ["Q1", "Q2", "Q3", "Q4"]:
        raise HTTPException( #специальный класс в FastAPI для возврата HTTP ошибок.
            #Не забудьте добавть его вызов в 1 строке
                status_code=400,
                detail="Неверный квадрант. Используйте: Q1, Q2, Q3, Q4" #текст, который будет
            #   выведен пользователю
    )
    result = await db.execute(_visible_tasks_query(current_user))

    tasks = result.scalars().all()

    return [
        task for task in tasks
        if task.quadrant == quadrant
    ]

@router.get("/status/{status}", response_model=List[TaskResponse])
async def get_tasks_by_status(
    status: str,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> List[TaskResponse]:
    if status not in ["completed", "pending"]:
        raise HTTPException(
            status_code=404,
            detail=f"Статус '{status}' не найден. Используйте: completed, pending"
        )

    is_completed = (status == "completed")
    result = await db.execute(
        _visible_tasks_query(current_user).where(Task.completed == is_completed)
    )

    tasks = result.scalars().all()

    return tasks

@router.get("/today", response_model=List[TaskResponse])
async def get_tasks_due_today(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> List[TaskResponse]:
    result = await db.execute(
        _visible_tasks_query(current_user)
        .where(Task.deadline_at == date.today())
        .where(Task.completed.is_(False))
    )
    tasks = result.scalars().all()
    return [TaskResponse.model_validate(task) for task in tasks]

@router.get("/search", response_model=List[TaskResponse])
async def search_tasks(
    q: str = Query(..., min_length=2), 
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> List[TaskResponse]:
    keyword = f"%{q.lower()}%"
    result = await db.execute(
        _visible_tasks_query(current_user).where(
            (Task.title.ilike(keyword)) |
            (Task.description.ilike(keyword))
        )
    )
    tasks = result.scalars().all()

    if not tasks:
        raise HTTPException(status_code=404, detail="По данному запросу ничего ненайдено")
    return tasks
    
@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_by_id(
        task_id: int,
        db: AsyncSession = Depends(get_async_session),
        current_user: User = Depends(get_current_user)
) -> TaskResponse:
 # SELECT * FROM tasks WHERE id = task_id
    result = await db.execute(
        _visible_tasks_query(current_user).where(Task.id == task_id)
    )
 # Получаем одну задачу или None
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task

@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_task(
    task: TaskCreate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> TaskResponse:

    # Создаем объект задачи
    new_task = Task(
        title=task.title,
        description=task.description,
        is_important=task.is_important,
        deadline_at=task.deadline_at,
        completed=False,
        user_id=current_user.id
    )

    # Определяем квадрант
    new_task.saved_quadrant = new_task.calculate_quadrant()

    # Сохраняем задачу в БД
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)

    return new_task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> TaskResponse:
 # ШАГ 1: по аналогии с GET ищем задачу по ID
    result = await db.execute(
        _visible_tasks_query(current_user).where(Task.id == task_id)
    )
    # Получаем одну задачу или None
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    # ШАГ 2: Получаем и обновляем только переданные поля (exclude_unset=True)
    # Без exclude_unset=True все None поля тоже попадут в БД
    update_data = task_update.model_dump(exclude_unset=True)

    # ШАГ 3: Обновить атрибуты объекта
    for field, value in update_data.items():
        setattr(task, field, value) # task.field = value

    # ШАГ 4: Пересчитываем квадрант, если изменились важность или срочность
    task.saved_quadrant = task.calculate_quadrant()
    await db.commit() # UPDATE tasks SET ... WHERE id = task_id
    await db.refresh(task) # Обновить объект из БД

    return task


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> TaskResponse:
    result = await db.execute(
        _visible_tasks_query(current_user).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    task.completed = True
    task.completed_at = datetime.now()

    await db.commit()
    await db.refresh(task)

    return task

@router.delete("/{task_id}", status_code=status.HTTP_200_OK)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user)
) -> dict:
    result = await db.execute(
        _visible_tasks_query(current_user).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    # Сохраняем информацию для ответа
    deleted_task_info = {
        "id": task.id,
        "title": task.title
    }

    await db.delete(task) # Помечаем для удаления
    await db.commit() # DELETE FROM tasks WHERE id = task_id

    return {
        "message": "Задача успешно удалена",
        "id": deleted_task_info["id"],
        "title": deleted_task_info["title"]
    }

