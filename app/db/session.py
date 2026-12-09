from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

# Создаем асинхронный движок
engine = create_async_engine(settings.DATABASE_URL, echo=settings.APP_DEBUG)

# Фабрика сессий
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


# Зависимость для получения сессии в маршрутах
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session