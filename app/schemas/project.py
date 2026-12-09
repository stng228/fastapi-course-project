from pydantic import BaseModel
from app.schemas.user import UserRead

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None
    owner_id: int

class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None

class ProjectRead(BaseModel):
    id: int
    name: str
    description: str | None
    owner_id: int
    owner: UserRead | None = None

    model_config = {"from_attributes": True}