from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: ProjectCreate) -> Project:
        project = Project(**data.model_dump())
        self.db.add(project)
        await self.db.commit()
        return await self.get(project.id)

    async def list(self) -> Sequence[Project]:
        result = await self.db.execute(select(Project).options(selectinload(Project.owner)))
        return result.scalars().all()

    async def get(self, project_id: int) -> Project | None:
        result = await self.db.execute(
            select(Project).where(Project.id == project_id).options(selectinload(Project.owner))
        )
        return result.scalar_one_or_none()

    async def update(self, project_id: int, data: ProjectUpdate) -> Project | None:
        project = await self.get(project_id)
        if not project:
            return None

        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(project, key, value)

        await self.db.commit()
        return await self.get(project_id)

    async def delete(self, project_id: int) -> bool:
        project = await self.get(project_id)
        if not project:
            return False
        await self.db.delete(project)
        await self.db.commit()
        return True