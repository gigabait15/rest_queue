from __future__ import annotations

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.config.settings import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=0,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency для получения асинхронной сессии базы данных.

    Создает сессию, передает её в обработчик запроса и автоматически
    закрывает после завершения. В случае ошибки выполняет rollback.

    Yields:
        AsyncSession: Асинхронная сессия SQLAlchemy

    Example:
        ```python
        @router.get("/items")
        async def get_items(session: AsyncSession = Depends(get_async_session)):
            # Использование сессии
            result = await session.execute(select(Item))
            return result.scalars().all()
        ```
    """
    async with async_session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
