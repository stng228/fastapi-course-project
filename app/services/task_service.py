from typing import Sequence
from sqlalchemy import select, func, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.task import Task
from app.models.tag import Tag
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_tags(self, tag_ids: list[int]) -> list[Tag]:
        if not tag_ids:
            return []
        result = await self.db.execute(select(Tag).where(Tag.id.in_(tag_ids)))
        return list(result.scalars().all())

    async def create(self, data: TaskCreate, project_id: int) -> Task:
        task_data = data.model_dump(exclude={"tag_ids"})
        task_data["project_id"] = project_id  # <--- Берем ID проекта из URL
        tags = await self._get_tags(data.tag_ids)

        task = Task(**task_data, tags=tags)
        self.db.add(task)
        await self.db.commit()

        return await self.get(task.id)

    async def get(self, task_id: int) -> Task | None:
        result = await self.db.execute(
            select(Task)
            .where(Task.id == task_id)
            .options(selectinload(Task.tags), selectinload(Task.assignee))
        )
        return result.scalar_one_or_none()

    async def get_paginated(
            self,
            page: int = 1,
            size: int = 10,
            sort_by: str = "created_at",
            order: str = "desc",
            status: str | None = None,
            project_id: int | None = None,
            tag: str | None = None
    ) -> tuple[Sequence[Task], int]:

        query = select(Task).options(selectinload(Task.tags), selectinload(Task.assignee))
        count_query = select(func.count()).select_from(Task)

        if status:
            query = query.where(Task.status == status)
            count_query = count_query.where(Task.status == status)
        if project_id:
            query = query.where(Task.project_id == project_id)
            count_query = count_query.where(Task.project_id == project_id)
        if tag:
            query = query.join(Task.tags).where(Tag.name == tag)
            count_query = count_query.join(Task.tags).where(Tag.name == tag)

        sort_column = getattr(Task, sort_by, Task.created_at)
        if order == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))

        query = query.offset((page - 1) * size).limit(size)

        total = await self.db.scalar(count_query)
        result = await self.db.execute(query)

        return result.scalars().all(), total or 0

    async def update(self, task_id: int, data: TaskUpdate) -> Task | None:
        task = await self.get(task_id)
        if task is None:
            return None

        update_data = data.model_dump(exclude_unset=True, exclude={"tag_ids"})
        for key, value in update_data.items():
            setattr(task, key, value)

        if data.tag_ids is not None:
            task.tags = await self._get_tags(data.tag_ids)

        await self.db.commit()
        return await self.get(task_id)

    async def delete(self, task_id: int) -> bool:
        task = await self.get(task_id)
        if task is None:
            return False
        await self.db.delete(task)
        await self.db.commit()
        return True