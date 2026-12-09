from fastapi import APIRouter

from app.api.v1 import tasks, users, projects, comments, auth, attachments

router = APIRouter()
router.include_router(auth.router)
router.include_router(users.router)
router.include_router(projects.router)
router.include_router(tasks.router)
router.include_router(comments.router)
router.include_router(attachments.router)