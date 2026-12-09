from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from app.schemas.tag import TagRead
from app.schemas.user import UserRead

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: str = Field("todo")
    assignee_id: Optional[int] = None
    tag_ids: List[int] = []

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[str] = None
    assignee_id: Optional[int] = None
    tag_ids: Optional[List[int]] = None

class TaskRead(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    project_id: int
    assignee_id: Optional[int]
    created_at: datetime
    updated_at: datetime
    tags: List[TagRead] = []
    assignee: Optional[UserRead] = None

    model_config = {"from_attributes": True}