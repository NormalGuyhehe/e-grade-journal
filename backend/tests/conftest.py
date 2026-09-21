"""
Общие pytest-фикстуры для тестирования ЭЖО.
"""

import asyncio
from datetime import date
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.composition import Application
from app.models.base import Base
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.grade_service import GradeService


@pytest.fixture(scope="session")
def event_loop_policy():
    """Политика event loop для pytest-asyncio."""
    return asyncio.DefaultEventLoopPolicy()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Создаёт изолированную in-memory БД для каждого теста."""
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        echo=False,
        connect_args={"check_same_thread": False},
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def app() -> AsyncGenerator[Application, None]:
    """Создаёт Application с in-memory БД для тестов."""
    test_app = Application()
    await test_app.initialize()
    yield test_app
    await test_app.drop_tables()
    await test_app.shutdown()


@pytest_asyncio.fixture(scope="function")
async def uow(app: Application):
    """Предоставляет Unit of Work для тестов."""
    return app.create_uow()


@pytest.fixture
def student_service(app: Application) -> StudentService:
    return app.create_student_service()


@pytest.fixture
def subject_service(app: Application) -> SubjectService:
    return app.create_subject_service()


@pytest.fixture
def grade_service(app: Application) -> GradeService:
    return app.create_grade_service()


@pytest_asyncio.fixture
async def sample_student(uow) -> Student:
    async with uow:
        student = await uow.students.create("Иванов Иван Иванович", "ИТ-21")
        await uow.commit()
        return student


@pytest_asyncio.fixture
async def sample_subject(uow) -> Subject:
    async with uow:
        subject = await uow.subjects.create("Математический анализ")
        await uow.commit()
        return subject


@pytest_asyncio.fixture
async def sample_grade(uow, sample_student: Student, sample_subject: Subject) -> Grade:
    async with uow:
        grade = await uow.grades.create(
            student_id=sample_student.id,
            subject_id=sample_subject.id,
            score=85.5,
            assigned_date=date(2025, 1, 15),
        )
        await uow.commit()
        return grade
