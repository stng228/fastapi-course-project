from fastapi import APIRouter, HTTPException, status

from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.task_service import task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
def get_tasks() -> list[dict]:
    """Список всех задач."""
    return task_service.list()


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int) -> dict:
    """Задача по идентификатору."""
    task = task_service.get(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> dict:
    """Создание задачи."""
    return task_service.create(payload)


@router.put("/{task_id}", response_model=TaskRead)
def update_task(task_id: int, payload: TaskUpdate) -> dict:
    """Обновление задачи."""
    task = task_service.update(task_id, payload)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    """Удаление задачи."""
    if not task_service.delete(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")