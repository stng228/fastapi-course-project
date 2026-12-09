from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.schemas.common import Page
from app.services.task_service import TaskService
from app.repositories.task import TaskRepository

router = APIRouter(tags=["tasks"])

# Внедрение зависимостей для Сервиса
def get_task_service(db: AsyncSession = Depends(get_db)) -> TaskService:
    repo = TaskRepository(db)
    return TaskService(repo)

@router.post("/projects/{project_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task_in_project(
    project_id: int,
    payload: TaskCreate,
    service: TaskService = Depends(get_task_service),
    current_user: User = Depends(get_current_user)
):
    return await service.create(payload, project_id)

@router.get("/tasks", response_model=Page[TaskRead])
async def get_tasks(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sort_by: str = Query("created_at"),
    order: str = Query("desc"),
    status: str | None = Query(None),
    project_id: int | None = Query(None),
    tag: str | None = Query(None),
    service: TaskService = Depends(get_task_service),
    current_user: User = Depends(get_current_user)
):
    items, total = await service.get_paginated(
        page=page, size=size, sort_by=sort_by, order=order,
        status=status, project_id=project_id, tag=tag
    )
    pages = (total + size - 1) // size if total > 0 else 0
    return {"items": items, "total": total, "page": page, "size": size, "pages": pages}

@router.get("/tasks/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    current_user: User = Depends(get_current_user)
):
    return await service.get(task_id) # Если не найдет, сервис выбросит NotFoundException

@router.put("/tasks/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    service: TaskService = Depends(get_task_service),
    current_user: User = Depends(get_current_user)
):
    return await service.update(task_id, payload)

@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    current_user: User = Depends(get_current_user)
):
    await service.delete(task_id)