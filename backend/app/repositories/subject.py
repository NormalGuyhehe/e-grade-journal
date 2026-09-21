"""Репозиторий дисциплин."""

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import EntityNotFoundError, DuplicateEntityError, DatabaseError
from app.models.subject import Subject


class SubjectRepository:
    """
    Репозиторий для работы с дисциплинами.
    Реализует ISubjectRepository.
    """

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, subject_id: int) -> Subject | None:
        """Получить дисциплину по ID."""
        result = await self._session.execute(
            select(Subject).where(Subject.id == subject_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Subject]:
        """Получить все дисциплины."""
        result = await self._session.execute(select(Subject).order_by(Subject.title))
        return list(result.scalars().all())

    async def create(self, title: str) -> Subject:
        """Создать дисциплину."""
        subject = Subject(title=title)
        self._session.add(subject)

        try:
            await self._session.flush()
        except IntegrityError as e:
            raise DuplicateEntityError("Дисциплина", "title", title) from e

        return subject

    async def update(self, subject_id: int, title: str | None = None) -> Subject:
        """Обновить дисциплину."""
        subject = await self.get_by_id(subject_id)
        if subject is None:
            raise EntityNotFoundError("Дисциплина", subject_id)

        if title is not None:
            subject.title = title
            try:
                await self._session.flush()
            except IntegrityError as e:
                raise DuplicateEntityError("Дисциплина", "title", title) from e
        else:
            await self._session.flush()

        return subject

    async def delete(self, subject_id: int) -> None:
        """Удалить дисциплину (каскадно удаляются оценки)."""
        result = await self._session.execute(
            delete(Subject).where(Subject.id == subject_id)
        )
        if result.rowcount == 0:
            raise EntityNotFoundError("Дисциплина", subject_id)
        await self._session.flush()

    async def exists_by_title(self, title: str) -> bool:
        """Проверить существование дисциплины по названию."""
        result = await self._session.execute(
            select(Subject.id).where(Subject.title == title).limit(1)
        )
        return result.scalar_one_or_none() is not None
