from datetime import datetime
from pydantic import BaseModel
from app.schemas.user import UserRead

class CommentCreate(BaseModel):
    text: str
    user_id: int

class CommentRead(BaseModel):
    id: int
    text: str
    task_id: int
    user_id: int
    created_at: datetime
    author: UserRead | None = None

    model_config = {"from_attributes": True}