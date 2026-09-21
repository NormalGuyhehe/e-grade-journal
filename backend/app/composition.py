"""
Composition Root — единый класс, управляющий всеми зависимостями бэкенда.
Единственная точка входа: Application().run()
"""

import asyncio
import sys
from pathlib import Path

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.core.uow import SQLAlchemyUnitOfWork
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.grade_service import GradeService
from app.api.bridge import Api


class Application:
    """
    Композиционный корень приложения.

    Использование:
        Application().run()          # запуск desktop-приложения
        app = Application()          # для тестов
        await app.initialize()       # инициализация БД
        api = app.create_api()       # получение API
    """

    def __init__(self):
        self._initialized = False

        # ── Инфраструктура БД ────────────────────────────────────
        connect_args = {}
        if settings.is_sqlite:
            connect_args["check_same_thread"] = False

        self._engine = create_async_engine(
            settings.database_url,
            echo=settings.debug,
            connect_args=connect_args,
        )

        # Включаем foreign keys для SQLite
        if settings.is_sqlite:

            @event.listens_for(self._engine.sync_engine, "connect")
            def set_sqlite_pragma(dbapi_conn, connection_record):
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

        self._session_factory = async_sessionmaker(
            bind=self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    # ── Жизненный цикл ───────────────────────────────────────────

    async def initialize(self) -> None:
        """Инициализация БД (создание таблиц)."""
        if self._initialized:
            return
        from app.models.base import Base

        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        self._initialized = True

    async def shutdown(self) -> None:
        """Завершение работы (закрытие соединений)."""
        await self._engine.dispose()
        self._initialized = False

    def run(self) -> None:
        """
        Полный запуск приложения:
        1. Инициализация БД
        2. Запуск pywebview окна
        """
        # Добавляем backend/ в sys.path для корректных импортов
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

        # 1. Инициализируем БД
        asyncio.run(self._init_and_run())

    async def _init_and_run(self) -> None:
        """Асинхронная инициализация + запуск UI."""
        await self.initialize()
        print(f"[ЭЖО] База данных инициализирована: {settings.database_url}")
        self._start_ui()

    def _start_ui(self) -> None:
        """Запуск pywebview окна."""
        try:
            import webview

            api = self.create_api()

            frontend_path = settings.frontend_dir / "index.html"
            if frontend_path.exists():
                url = str(frontend_path)
            else:
                url = "data:text/html,<h1>ЭЖО</h1><p>Фронтенд не собран. Выполните cd frontend && npm run build</p>"

            webview.create_window(
                settings.window_title,
                url=url,
                js_api=api,
                width=settings.window_width,
                height=settings.window_height,
                resizable=True,
            )
            webview.start(debug=settings.debug)

        except ImportError:
            print("[ЭЖО] pywebview не установлен. Запуск в headless-режиме.")
            print("[ЭЖО] API доступен через Application().create_api()")

    # ── Фабрики зависимостей ─────────────────────────────────────

    def create_uow(self) -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork(self._session_factory)

    def create_student_service(self) -> StudentService:
        return StudentService(self.create_uow)

    def create_subject_service(self) -> SubjectService:
        return SubjectService(self.create_uow)

    def create_grade_service(self) -> GradeService:
        return GradeService(self.create_uow)

    def create_api(self) -> Api:
        return Api(self.create_uow)

    # ── Утилиты для тестов ───────────────────────────────────────

    async def drop_tables(self) -> None:
        from app.models.base import Base

        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    async def reset_database(self) -> None:
        await self.drop_tables()
        await self.initialize()
