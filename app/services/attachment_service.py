import os
import uuid
from typing import Sequence
from fastapi import UploadFile, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.attachment import Attachment
from app.models.task import Task
from app.core.config import settings

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".pdf", ".doc", ".docx", ".txt", ".zip"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


class AttachmentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.upload_dir = getattr(settings, "UPLOAD_DIR", "uploads")
        os.makedirs(self.upload_dir, exist_ok=True)

    async def create(self, task_id: int, user_id: int, file: UploadFile) -> Attachment:
        # Проверка расширения
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {ext} not allowed"
            )

        # Чтение файла для проверки размера
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File too large (max 5MB)"
            )

        # Сохранение файла на диск
        unique_filename = f"{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(self.upload_dir, unique_filename)

        with open(file_path, "wb") as buffer:
            buffer.write(content)

        # Запись в БД
        attachment = Attachment(
            filename=file.filename,
            file_path=file_path,
            content_type=file.content_type or "application/octet-stream",
            size=len(content),
            task_id=task_id,
            user_id=user_id
        )
        self.db.add(attachment)
        await self.db.commit()

        result = await self.db.execute(
            select(Attachment).where(Attachment.id == attachment.id).options(selectinload(Attachment.author))
        )
        return result.scalar_one()

    async def list_for_task(self, task_id: int) -> Sequence[Attachment]:
        result = await self.db.execute(
            select(Attachment).where(Attachment.task_id == task_id).options(selectinload(Attachment.author))
        )
        return result.scalars().all()

    async def get(self, attachment_id: int) -> Attachment | None:
        result = await self.db.execute(
            select(Attachment).where(Attachment.id == attachment_id).options(selectinload(Attachment.author))
        )
        return result.scalar_one_or_none()

    async def delete(self, attachment_id: int) -> bool:
        attachment = await self.get(attachment_id)
        if not attachment:
            return False

        # Удаляем файл с диска
        if os.path.exists(attachment.file_path):
            os.remove(attachment.file_path)

        await self.db.delete(attachment)
        await self.db.commit()
        return True