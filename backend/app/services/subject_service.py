"""Сервис для работы с дисциплинами."""

from app.core.exceptions import EntityNotFoundError
from app.core.uow import SQLAlchemyUnitOfWork
from app.schemas.subject import SubjectCreate, SubjectUpdate, SubjectRead


class SubjectService:
    """Сервис для управления дисциплинами."""

    def __init__(self, uow_factory):
        self._uow_factory = uow_factory

    async def get_subject(self, subject_id: int) -> SubjectRead:
        """Получить дисциплину по ID."""
        async with self._uow_factory() as uow:
            subject = await uow.subjects.get_by_id(subject_id)
            if subject is None:
                raise EntityNotFoundError("Дисциплина", subject_id)
            return SubjectRead.model_validate(subject)

    async def get_all_subjects(self) -> list[SubjectRead]:
        """Получить все дисциплины."""
        async with self._uow_factory() as uow:
            subjects = await uow.subjects.get_all()
            return [SubjectRead.model_validate(s) for s in subjects]

    async def create_subject(self, data: SubjectCreate) -> SubjectRead:
        """Создать дисциплину."""
        async with self._uow_factory() as uow:
            subject = await uow.subjects.create(data.title)
            await uow.commit()
            return SubjectRead.model_validate(subject)

    async def update_subject(self, subject_id: int, data: SubjectUpdate) -> SubjectRead:
        """Обновить дисциплину."""
        async with self._uow_factory() as uow:
            subject = await uow.subjects.update(subject_id, title=data.title)
            await uow.commit()
            return SubjectRead.model_validate(subject)

    async def delete_subject(self, subject_id: int) -> None:
        """Удалить дисциплину."""
        async with self._uow_factory() as uow:
            await uow.subjects.delete(subject_id)
            await uow.commit()
