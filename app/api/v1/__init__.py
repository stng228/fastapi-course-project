from fastapi import APIRouter

from app.api.v1 import tasks, users, projects, comments

router = APIRouter()
router.include_router(users.router)
router.include_router(projects.router)
router.include_router(tasks.router)
router.include_router(comments.router)