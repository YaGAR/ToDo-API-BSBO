from fastapi import HTTPException, Query, APIRouter
from typing import List, Dict, Any
from datetime import datetime

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={404: {"description": "Not found"}},
)

tasks_db: List[Dict[str, Any]] = [
    {
        "id": 1,
        "title": "Сдать проект по FastAPI",
        "description": "Завершить разработку API и написать документацию",
        "is_important": True,
        "is_urgent": True,
        "quadrant": "Q1",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 2,
        "title": "Изучить SQLAlchemy",
        "description": "Прочитать документацию и попробовать примеры",
        "is_important": True,
        "is_urgent": False,
        "quadrant": "Q2",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 3,
        "title": "Сходить на лекцию",
        "description": None,
        "is_important": False,
        "is_urgent": True,
        "quadrant": "Q3",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 4,
        "title": "Посмотреть сериал",
        "description": "Новый сезон любимого сериала",
        "is_important": False,
        "is_urgent": False,
        "quadrant": "Q4",
        "completed": True,
        "created_at": datetime.now()
    },
    {
        "id": 5,
        "title": "Прочитать книгу",
        "description": "Новый сезон любимого сериала",
        "is_important": False,
        "is_urgent": False,
        "quadrant": "Q4",
        "completed": True,
        "created_at": datetime.now()
    },
    {
        "id": 6,
        "title": "Посмотреть фильм",
        "description": "Новый сезон любимого сериала",
        "is_important": False,
        "is_urgent": False,
        "quadrant": "Q4",
        "completed": False,
        "created_at": datetime.now()
    },
]

@router.get("")
async def get_all_tasks() -> dict:
    return {
        "count": len(tasks_db), # считает количество записей в хранилище
        "tasks": tasks_db # выводит всё, чта есть в хранилище
    }

@router.get("/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in ["Q1", "Q2", "Q3", "Q4"]:
        raise HTTPException( #специальный класс в FastAPI для возврата HTTP ошибок.
            #Не забудьте добавть его вызов в 1 строке
                status_code=400,
                detail="Неверный квадрант. Используйте: Q1, Q2, Q3, Q4" #текст, который будет
            #   выведен пользователю
    )
    
    filtered_tasks = [
        task # ЧТО добавляем в список
        for task in tasks_db # ОТКУДА берем элементы
        if task["quadrant"] == quadrant # УСЛОВИЕ фильтрации
    ]   

    return {
        "quadrant": quadrant,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    }  
 
@router.get("/stats")
async def get_tasks_stats() -> dict:
    quadrant_counts = {
        quadrant: sum(1 for task in tasks_db if task["quadrant"] == quadrant)
        for quadrant in ["Q1", "Q2", "Q3", "Q4"]
    }
    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": quadrant_counts,
        "by_status": {
            "completed": sum(1 for task in tasks_db if not task["completed"]),
            "pending": sum(1 for task in tasks_db if task["completed"]),
        }
    }

@router.get("/status/{status}")
async def get_tasks_by_status(status: str) -> dict:
    if status not in ["completed", "pending"]:
        raise HTTPException(
            status_code=404,
            detail=f"Статус '{status}' не найден. Используйте: completed, pending"
        )

    completed = status == "completed"
    filtered_tasks = [task for task in tasks_db if task["completed"] == completed]
    return {
        "status": status,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks,
    }

@router.get("/search")
async def search_tasks(q: str = Query(..., min_length=2)) -> dict:
    query = q.casefold()
    matching_tasks = [
        task
        for task in tasks_db
        if query in task["title"].casefold()
        or (task["description"] and query in task["description"].casefold())
    ]
    return {
        "query": q,
        "count": len(matching_tasks),
        "tasks": matching_tasks,
    }

@router.get("/{task_id}")
async def get_task_by_id(task_id: int) -> dict:
    task = next((task for task in tasks_db if task["id"] == task_id), None)
    if not task:
        raise HTTPException(
            status_code=404,
            detail=f"Задача с id {task_id} не найдена"
        )
    return task