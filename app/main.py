from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.v1 import router as v1_router
from app.db.session import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Таблицы теперь создаются только через Alembic
    yield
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