"""
Асинхронное подключение к базе данных.
Используется SQLAlchemy 2.0 в AsyncIO-режиме.
Поддерживает SQLite (aiosqlite) и PostgreSQL (asyncpg).
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings

# ── Движок ───────────────────────────────────────────────────────
# Для SQLite необходимо отключить check_same_thread,
# т.к. aiosqlite работает в отдельном потоке.
connect_args = {}
if settings.is_sqlite:
    connect_args["check_same_thread"] = False

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    connect_args=connect_args,
    # Для SQLite in-memory тестов:
    # poolclass=StaticPool  (при необходимости)
)

# ── Фабрика сессий ──────────────────────────────────────────────
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Контекстный менеджер для получения асинхронной сессии БД.
    Автоматически коммитит при успешном выходе и откатывает при исключении.

    Использование:
        async with get_session() as session:
            session.add(obj)
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def create_tables():
    """Создаёт все таблицы, описанные в ORM-моделях."""
    from app.models.base import Base  # noqa: F811 — импорт здесь для избежания circular

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_tables():
    """Удаляет все таблицы (для тестов)."""
    from app.models.base import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
