from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.comment import Comment
from app.schemas.comment import CommentCreate


class CommentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, task_id: int, data: CommentCreate) -> Comment:
        comment = Comment(task_id=task_id, **data.model_dump())
        self.db.add(comment)
        await self.db.commit()

        result = await self.db.execute(
            select(Comment).where(Comment.id == comment.id).options(selectinload(Comment.author))
        )
        return result.scalar_one()

    async def list_for_task(self, task_id: int) -> Sequence[Comment]:
        result = await self.db.execute(
            select(Comment)
            .where(Comment.task_id == task_id)
            .options(selectinload(Comment.author))
        )
        return result.scalars().all()