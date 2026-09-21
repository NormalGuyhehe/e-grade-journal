"""Репозиторий оценок."""

from datetime import date

from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import EntityNotFoundError
from app.models.grade import Grade
from app.models.student import Student


class GradeRepository:
    """
    Репозиторий для работы с оценками.
    Реализует IGradeRepository.
    """

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, grade_id: int) -> Grade | None:
        """Получить оценку по ID."""
        result = await self._session.execute(select(Grade).where(Grade.id == grade_id))
        return result.scalar_one_or_none()

    async def get_by_student(
        self,
        student_id: int,
        subject_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Grade]:
        """Получить оценки студента с фильтрами."""
        query = select(Grade).where(Grade.student_id == student_id)

        if subject_id is not None:
            query = query.where(Grade.subject_id == subject_id)
        if date_from is not None:
            query = query.where(Grade.assigned_date >= date_from)
        if date_to is not None:
            query = query.where(Grade.assigned_date <= date_to)

        query = query.order_by(Grade.assigned_date.desc())
        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def get_by_subject(
        self,
        subject_id: int,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Grade]:
        """Получить оценки по предмету с фильтрами."""
        query = select(Grade).where(Grade.subject_id == subject_id)

        if date_from is not None:
            query = query.where(Grade.assigned_date >= date_from)
        if date_to is not None:
            query = query.where(Grade.assigned_date <= date_to)

        query = query.order_by(Grade.assigned_date.desc())
        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def get_all(
        self,
        group_name: str | None = None,
        subject_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Grade]:
        """Получить все оценки с фильтрами."""
        query = select(Grade)

        if group_name is not None:
            query = query.join(Student).where(Student.group_name == group_name)
        if subject_id is not None:
            query = query.where(Grade.subject_id == subject_id)
        if date_from is not None:
            query = query.where(Grade.assigned_date >= date_from)
        if date_to is not None:
            query = query.where(Grade.assigned_date <= date_to)

        query = query.order_by(Grade.assigned_date.desc())
        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def create(
        self,
        student_id: int,
        subject_id: int,
        score: float,
        assigned_date: date,
    ) -> Grade:
        """Создать оценку."""
        grade = Grade(
            student_id=student_id,
            subject_id=subject_id,
            score=score,
            assigned_date=assigned_date,
        )
        self._session.add(grade)
        await self._session.flush()
        return grade

    async def update(
        self,
        grade_id: int,
        score: float | None = None,
        assigned_date: date | None = None,
    ) -> Grade:
        """Обновить оценку."""
        grade = await self.get_by_id(grade_id)
        if grade is None:
            raise EntityNotFoundError("Оценка", grade_id)

        if score is not None:
            grade.score = score
        if assigned_date is not None:
            grade.assigned_date = assigned_date

        await self._session.flush()
        return grade

    async def delete(self, grade_id: int) -> None:
        """Удалить оценку."""
        result = await self._session.execute(delete(Grade).where(Grade.id == grade_id))
        if result.rowcount == 0:
            raise EntityNotFoundError("Оценка", grade_id)
        await self._session.flush()

    async def calculate_average(
        self,
        student_id: int | None = None,
        subject_id: int | None = None,
        group_name: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> float | None:
        """Рассчитать средний балл с фильтрами."""
        query = select(func.avg(Grade.score))

        if student_id is not None:
            query = query.where(Grade.student_id == student_id)
        if subject_id is not None:
            query = query.where(Grade.subject_id == subject_id)
        if group_name is not None:
            query = query.join(Student).where(Student.group_name == group_name)
        if date_from is not None:
            query = query.where(Grade.assigned_date >= date_from)
        if date_to is not None:
            query = query.where(Grade.assigned_date <= date_to)

        result = await self._session.execute(query)
        avg = result.scalar_one_or_none()
        return float(avg) if avg is not None else None
