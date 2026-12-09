from datetime import datetime
from pydantic import BaseModel
from app.schemas.user import UserRead

class AttachmentRead(BaseModel):
    id: int
    filename: str
    file_path: str
    content_type: str
    size: int
    task_id: int
    user_id: int
    created_at: datetime
    author: UserRead | None = None

    model_config = {"from_attributes": True}