from datetime import datetime, timezone
from typing import Optional

from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    """In-memory хранилище задач (для Лабораторной №1)."""

    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._counter: int = 0

    def create(self, data: TaskCreate) -> dict:
        self._counter += 1
        now = datetime.now(timezone.utc)
        task = {
            "id": self._counter,
            "title": data.title,
            "description": data.description,
            "created_at": now,
            "updated_at": now,
        }
        self._tasks[task["id"]] = task
        return task

    def list(self) -> list[dict]:
        return list(self._tasks.values())

    def get(self, task_id: int) -> Optional[dict]:
        return self._tasks.get(task_id)

    def update(self, task_id: int, data: TaskUpdate) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        task.update(update_data)
        task["updated_at"] = datetime.now(timezone.utc)
        return task

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None


# Singleton — один экземпляр на всё приложение (для лабы 1 ок, в Лаб.2 заменим на БД)
task_service = TaskService()