"""Репозиторий студентов."""

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import EntityNotFoundError, DatabaseError
from app.models.student import Student


class StudentRepository:
    """
    Репозиторий для работы со студентами.
    Реализует IStudentRepository (проверяется через Protocol).
    """

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, student_id: int) -> Student | None:
        """Получить студента по ID."""
        result = await self._session.execute(
            select(Student).where(Student.id == student_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, group_name: str | None = None) -> list[Student]:
        """Получить всех студентов (опционально фильтр по группе)."""
        query = select(Student).order_by(Student.full_name)
        if group_name:
            query = query.where(Student.group_name == group_name)

        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def create(self, full_name: str, group_name: str) -> Student:
        """Создать студента."""
        student = Student(full_name=full_name, group_name=group_name)
        self._session.add(student)
        await self._session.flush()  # Получаем ID, но не коммитим
        return student

    async def update(
        self,
        student_id: int,
        full_name: str | None = None,
        group_name: str | None = None,
    ) -> Student:
        """Обновить студента."""
        student = await self.get_by_id(student_id)
        if student is None:
            raise EntityNotFoundError("Студент", student_id)

        if full_name is not None:
            student.full_name = full_name
        if group_name is not None:
            student.group_name = group_name

        await self._session.flush()
        return student

    async def delete(self, student_id: int) -> None:
        """Удалить студента (каскадно удаляются оценки)."""
        result = await self._session.execute(
            delete(Student).where(Student.id == student_id)
        )
        if result.rowcount == 0:
            raise EntityNotFoundError("Студент", student_id)
        await self._session.flush()
