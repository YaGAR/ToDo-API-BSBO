from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date
from sqlalchemy.sql import func
from database import Base

class Task(Base):
    __tablename__ = "tasks"
    id = Column(
        Integer,
        primary_key=True, # Первичный ключ
        index=True, # Создать индекс для быстрого поиска
        autoincrement=True # Автоматическая генерация
    )
    
    title = Column(
        Text, # Text = текст неограниченной длины
        nullable=False # Не может быть NULL
    )

    description = Column(
        Text,
        nullable=True # Может быть NULL
    )

    is_important = Column(
        Boolean,
        nullable=False,
        default=False # По умолчанию False
    )

    is_urgent = Column(
        Boolean,
        nullable=False,
        default=False
    )

    deadline_at = Column(
        Date,
        nullable=False
    )

    saved_quadrant = Column(
        "quadrant",
        String(2),
        nullable=False
    )

    completed = Column(
        Boolean,
        nullable=False,
        default=False
    )

    created_at = Column(
        DateTime(timezone=True), # С поддержкой часовых поясов
        server_default=func.now(), # Автоматически текущее время
        nullable=False
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True # NULL пока задача не завершена
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"), # Внешний ключ на пользователя
        nullable=False,
        index=True
    )

    owner = relationship(
        "User",
        back_populates="tasks" # Обратная связь с пользователем
    )

    @property
    def days_left(self) -> int:
        return (self.deadline_at - date.today()).days

    @property
    def quadrant(self) -> str:
        return self.calculate_quadrant()

    @property
    def is_urgent(self) -> bool:
        return self.days_left <= 3

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title='{self.title}', quadrant='{self.quadrant}')>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "is_important": self.is_important,
            "is_urgent": self.is_urgent,
            "quadrant": self.quadrant,
            "completed": self.completed,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "deadline_at": self.deadline_at,
            "days_left": self.days_left,
            "user_id": self.user_id
        }

    def calculate_quadrant(self) -> str:
        if self.is_important and self.is_urgent:
            return "Q1"
        elif self.is_important and not self.is_urgent:
            return "Q2"
        elif not self.is_important and self.is_urgent:
            return "Q3"
        else:
            return "Q4"