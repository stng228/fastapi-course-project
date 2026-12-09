from typing import Sequence
from sqlalchemy import select, func, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.task import Task
from app.models.tag import Tag


class TaskRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, task_id: int) -> Task | None:
        result = await self.db.execute(
            select(Task)
            .where(Task.id == task_id)
            .options(selectinload(Task.tags), selectinload(Task.assignee))
        )
        return result.scalar_one_or_none()

    async def get_tags_by_ids(self, tag_ids: list[int]) -> list[Tag]:
        if not tag_ids:
            return []
        result = await self.db.execute(select(Tag).where(Tag.id.in_(tag_ids)))
        return list(result.scalars().all())

    async def create(self, task: Task) -> Task:
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self.db.delete(task)
        await self.db.commit()

    async def commit(self):
        await self.db.commit()

    async def get_paginated(
            self, page: int, size: int, sort_by: str, order: str,
            status: str | None, project_id: int | None, tag: str | None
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