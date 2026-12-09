import logging
from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.attachment import AttachmentRead
from app.services.attachment_service import AttachmentService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["attachments"])


# Наша фоновая задача
def send_upload_notification(filename: str, user_email: str):
    # В реальности здесь была бы отправка email или запись в очередь (Celery)
    logger.info(f"BACKGROUND TASK: Пользователь {user_email} загрузил файл {filename}")


@router.post("/tasks/{task_id}/attachments", response_model=AttachmentRead, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
        task_id: int,
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = AttachmentService(db)
    attachment = await service.create(task_id, current_user.id, file)

    # Запускаем фоновую задачу
    background_tasks.add_task(send_upload_notification, attachment.filename, current_user.email)

    return attachment


@router.get("/tasks/{task_id}/attachments", response_model=list[AttachmentRead])
async def list_attachments(task_id: int, db: AsyncSession = Depends(get_db)):
    service = AttachmentService(db)
    return await service.list_for_task(task_id)


@router.get("/attachments/{attachment_id}", response_model=AttachmentRead)
async def get_attachment(attachment_id: int, db: AsyncSession = Depends(get_db)):
    service = AttachmentService(db)
    attachment = await service.get(attachment_id)
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")
    return attachment


@router.delete("/attachments/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_attachment(
        attachment_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = AttachmentService(db)
    if not await service.delete(attachment_id):
        raise HTTPException(status_code=404, detail="Attachment not found")