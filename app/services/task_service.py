from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: TaskCreate) -> Task:
        task = Task(**data.model_dump())
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def list(self) -> Sequence[Task]:
        result = await self.db.execute(select(Task))
        return result.scalars().all()

    async def get(self, task_id: int) -> Task | None:
        return await self.db.get(Task, task_id)

    async def update(self, task_id: int, data: TaskUpdate) -> Task | None:
        task = await self.get(task_id)
        if task is None:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(task, key, value)

        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete(self, task_id: int) -> bool:
        task = await self.get(task_id)
        if task is None:
            return False

        await self.db.delete(task)
        await self.db.commit()
        return True