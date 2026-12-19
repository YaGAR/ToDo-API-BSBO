from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
# Базовая схема для Task.
# Все поля, которые есть в нашей "базе данных" tasks_db
class TaskBase(BaseModel):
    title: str = Field(
        ..., # троеточие означает "обязательное поле"
        min_length=3,
        max_length=100,
        description="Название задачи")
    description: Optional[str] = Field(
        None, # None = необязательное поле
        max_length=500,
        description="Описание задачи")
    is_important: bool = Field(
        ...,
        description="Важность задачи")
    deadline_at: date = Field(
    ...,
    description="Плановая дата выполнения задачи",
    examples=["2026-12-25"]
    )
# Схема для создания новой задачи
# Наследует все поля от TaskBase
class TaskCreate(TaskBase):
    pass

# Схема для обновления задачи (используется в PUT)
# Все поля опциональные, т.к. мы можем захотеть обновить только title или status
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(
        None,
        min_length=3,
        max_length=100,
        description="Новое название задачи")
    description: Optional[str] = Field(
        None,
        max_length=500,
        description="Новое описание")
    is_important: Optional[bool] = Field(
        None,
        description="Новая важность")
    deadline_at: Optional[date] = Field(
        None,
        description="Новая дата дедлайна"
    )
    completed: Optional[bool] = Field(
        None,
        description="Статус выполнения")
# Модель для ответа (TaskResponse)
# При ответе сервер возвращает полную информацию о задаче,
# включая сгенерированные поля: id, quadrant, created_at, etc.
class TaskResponse(TaskBase):
    id: int = Field(
        ...,
        description="Уникальный идентификатор задачи",
        examples=[1])
    quadrant: str = Field(
        ...,
        description="Квадрант матрицы Эйзенхауэра (Q1, Q2, Q3, Q4)",
        examples=["Q1"])
    completed: bool = Field(
        default=False,
        description="Статус выполнения задачи")
    created_at: datetime = Field(
        ...,
        description="Дата и время создания задачи")
    is_urgent: bool = Field(
        ...,
        description="Автоматически рассчитанная срочность"
    )
    days_left: int = Field(
        ...,
        description="Количество дней до дедлайна"
    )
    class Config: # Config класс для работы с ORM (понадобится после подключения СУБД)
        from_attributes = True

class TaskDeadlineResponse(BaseModel):
    title: str
    description: Optional[str]
    created_at: datetime
    days_left: int

    class Config:
        from_attributes = True