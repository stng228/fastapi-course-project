from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate
from app.repositories.task import TaskRepository
from app.core.exceptions import NotFoundException


class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def create(self, data: TaskCreate, project_id: int) -> Task:
        task_data = data.model_dump(exclude={"tag_ids"})
        task_data["project_id"] = project_id
        tags = await self.repository.get_tags_by_ids(data.tag_ids)

        task = Task(**task_data, tags=tags)
        await self.repository.create(task)
        return await self.repository.get_by_id(task.id)

    async def get(self, task_id: int) -> Task:
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task not found")  # <--- Наше исключение
        return task

    async def get_paginated(self, **kwargs):
        return await self.repository.get_paginated(**kwargs)

    async def update(self, task_id: int, data: TaskUpdate) -> Task:
        task = await self.get(task_id)

        update_data = data.model_dump(exclude_unset=True, exclude={"tag_ids"})
        for key, value in update_data.items():
            setattr(task, key, value)

        if data.tag_ids is not None:
            task.tags = await self.repository.get_tags_by_ids(data.tag_ids)

        await self.repository.commit()
        return await self.repository.get_by_id(task_id)

    async def delete(self, task_id: int) -> None:
        task = await self.get(task_id)
        await self.repository.delete(task)