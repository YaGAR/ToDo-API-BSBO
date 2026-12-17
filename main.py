# Главный файл приложения
from fastapi import FastAPI
from routers import tasks, stats


app = FastAPI(
    title="ToDo лист API",
    description="API для управления задачами с использованием матрицы Эйзенхауэра",
    version="1.0.0",
    contact={
        "name": "Egor Baykov",
    }
)

app.include_router(tasks.router, prefix="/api/v1") #подключение роутера к приложению
app.include_router(stats.router, prefix="/api/v1")

@app.get("/")
async def get_tasks_stat() -> dict:
    return {"api_title": app.title,
            "api_description": app.description,
            "api_version": app.version,
            "api_author": app.contact["name"]
            }

@app.post("/tasks")
async def create_task(task: dict) -> dict:
    return {"message": "Задача успешно создана", "task": task}