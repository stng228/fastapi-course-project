from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1 import router as v1_router
from app.db.base import Base
from app.db.session import engine
# Обязательно импортируем модель, чтобы SQLAlchemy "увидела" её перед созданием таблиц
from app.models.task import Task  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    # При запуске создаем таблицы (если их нет)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # При выключении можно закрыть соединения
    await engine.dispose()


app = FastAPI(
    title="Task Manager API",
    version="1.0.0",
    description="Учебный проект по веб-программированию на FastAPI",
    lifespan=lifespan,
)

app.include_router(v1_router, prefix="/api/v1")


@app.get("/", tags=["root"])
def root() -> dict:
    return {"message": "Task Manager API", "docs": "/docs", "openapi": "/openapi.json"}