from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.comment import CommentCreate, CommentRead
from app.services.comment_service import CommentService

router = APIRouter(prefix="/tasks/{task_id}/comments", tags=["comments"])

@router.post("", response_model=CommentRead, status_code=status.HTTP_201_CREATED)
async def create_comment(task_id: int, payload: CommentCreate, db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    return await service.create(task_id, payload)

@router.get("", response_model=list[CommentRead])
async def list_comments(task_id: int, db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    return await service.list_for_task(task_id)