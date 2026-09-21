"""Сервис для работы со студентами."""

from app.core.exceptions import EntityNotFoundError
from app.core.uow import SQLAlchemyUnitOfWork
from app.schemas.student import StudentCreate, StudentUpdate, StudentRead


class StudentService:
    """
    Сервис для управления студентами.
    Зависит от Unit of Work (не от конкретных репозиториев).
    """

    def __init__(self, uow_factory):
        self._uow_factory = uow_factory

    async def get_student(self, student_id: int) -> StudentRead:
        """Получить студента по ID."""
        async with self._uow_factory() as uow:
            student = await uow.students.get_by_id(student_id)
            if student is None:
                raise EntityNotFoundError("Студент", student_id)
            return StudentRead.model_validate(student)

    async def get_all_students(
        self, group_name: str | None = None
    ) -> list[StudentRead]:
        """Получить всех студентов."""
        async with self._uow_factory() as uow:
            students = await uow.students.get_all(group_name)
            return [StudentRead.model_validate(s) for s in students]

    async def create_student(self, data: StudentCreate) -> StudentRead:
        """Создать студента."""
        async with self._uow_factory() as uow:
            student = await uow.students.create(data.full_name, data.group_name)
            await uow.commit()
            return StudentRead.model_validate(student)

    async def update_student(self, student_id: int, data: StudentUpdate) -> StudentRead:
        """Обновить студента."""
        async with self._uow_factory() as uow:
            student = await uow.students.update(
                student_id,
                full_name=data.full_name,
                group_name=data.group_name,
            )
            await uow.commit()
            return StudentRead.model_validate(student)

    async def delete_student(self, student_id: int) -> None:
        """Удалить студента."""
        async with self._uow_factory() as uow:
            await uow.students.delete(student_id)
            await uow.commit()
