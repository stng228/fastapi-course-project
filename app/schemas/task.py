from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Заголовок задачи")
    description: Optional[str] = Field(None, max_length=2000, description="Описание")


class TaskCreate(TaskBase):
    """Схема для создания задачи."""


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)


class TaskRead(TaskBase):
    id: int
    created_at: datetime
    updated_at: datetime