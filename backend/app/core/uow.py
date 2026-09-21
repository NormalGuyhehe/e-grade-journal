"""
Реализация Unit of Work для SQLAlchemy.
"""

from typing import Self
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from app.core.exceptions import DatabaseError
from app.repositories.student import StudentRepository
from app.repositories.subject import SubjectRepository
from app.repositories.grade import GradeRepository


class SQLAlchemyUnitOfWork:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory
        self._session: AsyncSession | None = None
        self._students: StudentRepository | None = None
        self._subjects: SubjectRepository | None = None
        self._grades: GradeRepository | None = None

    @property
    def students(self) -> StudentRepository:
        if self._students is None:
            raise RuntimeError("UnitOfWork not initialized. Use 'async with uow'.")
        return self._students

    @property
    def subjects(self) -> SubjectRepository:
        if self._subjects is None:
            raise RuntimeError("UnitOfWork not initialized. Use 'async with uow'.")
        return self._subjects

    @property
    def grades(self) -> GradeRepository:
        if self._grades is None:
            raise RuntimeError("UnitOfWork not initialized. Use 'async with uow'.")
        return self._grades

    async def __aenter__(self) -> Self:
        self._session = self._session_factory()
        await self._session.__aenter__()
        self._students = StudentRepository(self._session)
        self._subjects = SubjectRepository(self._session)
        self._grades = GradeRepository(self._session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._session is None:
            return
        try:
            if exc_type is not None:
                await self._session.rollback()
            else:
                await self._session.commit()
        except Exception as e:
            raise DatabaseError("Transaction error", e) from e
        finally:
            await self._session.__aexit__(exc_type, exc_val, exc_tb)
            self._session = None
            self._students = None
            self._subjects = None
            self._grades = None

    async def commit(self) -> None:
        if self._session is None:
            raise RuntimeError("UnitOfWork not initialized.")
        await self._session.commit()

    async def rollback(self) -> None:
        if self._session is None:
            raise RuntimeError("UnitOfWork not initialized.")
        await self._session.rollback()
