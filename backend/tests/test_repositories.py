"""
Тесты репозиториев: StudentRepository, SubjectRepository, GradeRepository.
Проверяет CRUD-операции, фильтрацию, агрегации, обработку ошибок.
"""

from datetime import date

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import EntityNotFoundError, DuplicateEntityError
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade
from app.repositories.student import StudentRepository
from app.repositories.subject import SubjectRepository
from app.repositories.grade import GradeRepository


class TestStudentRepository:
    """Тесты StudentRepository."""

    @pytest.mark.asyncio
    async def test_create_student(self, db_session: AsyncSession):
        """Студент успешно создаётся."""
        repo = StudentRepository(db_session)
        student = await repo.create("Петров Пётр", "ИТ-22")

        assert student.id is not None
        assert student.full_name == "Петров Пётр"
        assert student.group_name == "ИТ-22"

    @pytest.mark.asyncio
    async def test_get_by_id(self, db_session: AsyncSession):
        """Студент успешно получается по ID."""
        repo = StudentRepository(db_session)
        created = await repo.create("Сидоров Сидор", "ИТ-23")
        await db_session.flush()

        fetched = await repo.get_by_id(created.id)
        assert fetched is not None
        assert fetched.id == created.id
        assert fetched.full_name == "Сидоров Сидор"

    @pytest.mark.asyncio
    async def test_get_by_id_not_found(self, db_session: AsyncSession):
        """Возвращается None, если студент не найден."""
        repo = StudentRepository(db_session)
        result = await repo.get_by_id(99999)
        assert result is None

    @pytest.mark.asyncio
    async def test_get_all(self, db_session: AsyncSession):
        """Получение всех студентов."""
        repo = StudentRepository(db_session)
        await repo.create("Студент 1", "ИТ-21")
        await repo.create("Студент 2", "ИТ-22")
        await repo.create("Студент 3", "ИТ-21")
        await db_session.flush()

        students = await repo.get_all()
        assert len(students) == 3

    @pytest.mark.asyncio
    async def test_get_all_with_group_filter(self, db_session: AsyncSession):
        """Фильтрация студентов по группе."""
        repo = StudentRepository(db_session)
        await repo.create("Студент 1", "ИТ-21")
        await repo.create("Студент 2", "ИТ-22")
        await repo.create("Студент 3", "ИТ-21")
        await db_session.flush()

        students = await repo.get_all(group_name="ИТ-21")
        assert len(students) == 2
        assert all(s.group_name == "ИТ-21" for s in students)

    @pytest.mark.asyncio
    async def test_update_student(self, db_session: AsyncSession):
        """Студент успешно обновляется."""
        repo = StudentRepository(db_session)
        student = await repo.create("Старое имя", "ИТ-21")
        await db_session.flush()

        updated = await repo.update(
            student.id, full_name="Новое имя", group_name="ИТ-22"
        )
        assert updated.full_name == "Новое имя"
        assert updated.group_name == "ИТ-22"

    @pytest.mark.asyncio
    async def test_update_partial(self, db_session: AsyncSession):
        """Частичное обновление (только имя)."""
        repo = StudentRepository(db_session)
        student = await repo.create("Иванов", "ИТ-21")
        await db_session.flush()

        updated = await repo.update(student.id, full_name="Петров")
        assert updated.full_name == "Петров"
        assert updated.group_name == "ИТ-21"  # Не изменилась

    @pytest.mark.asyncio
    async def test_update_not_found(self, db_session: AsyncSession):
        """Исключение при обновлении несуществующего студента."""
        repo = StudentRepository(db_session)
        with pytest.raises(EntityNotFoundError):
            await repo.update(99999, full_name="Новое имя")

    @pytest.mark.asyncio
    async def test_delete_student(self, db_session: AsyncSession):
        """Студент успешно удаляется."""
        repo = StudentRepository(db_session)
        student = await repo.create("Удаляемый", "ИТ-21")
        await db_session.flush()

        await repo.delete(student.id)
        result = await repo.get_by_id(student.id)
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_not_found(self, db_session: AsyncSession):
        """Исключение при удалении несуществующего студента."""
        repo = StudentRepository(db_session)
        with pytest.raises(EntityNotFoundError):
            await repo.delete(99999)


class TestSubjectRepository:
    """Тесты SubjectRepository."""

    @pytest.mark.asyncio
    async def test_create_subject(self, db_session: AsyncSession):
        """Дисциплина успешно создаётся."""
        repo = SubjectRepository(db_session)
        subject = await repo.create("Физика")

        assert subject.id is not None
        assert subject.title == "Физика"

    @pytest.mark.asyncio
    async def test_create_duplicate(self, db_session: AsyncSession):
        """Исключение при создании дубликата."""
        repo = SubjectRepository(db_session)
        await repo.create("Математика")
        await db_session.flush()

        with pytest.raises(DuplicateEntityError):
            await repo.create("Математика")

    @pytest.mark.asyncio
    async def test_get_by_id(self, db_session: AsyncSession):
        """Дисциплина успешно получается по ID."""
        repo = SubjectRepository(db_session)
        created = await repo.create("Химия")
        await db_session.flush()

        fetched = await repo.get_by_id(created.id)
        assert fetched is not None
        assert fetched.title == "Химия"

    @pytest.mark.asyncio
    async def test_get_all(self, db_session: AsyncSession):
        """Получение всех дисциплин."""
        repo = SubjectRepository(db_session)
        await repo.create("Предмет 1")
        await repo.create("Предмет 2")
        await repo.create("Предмет 3")
        await db_session.flush()

        subjects = await repo.get_all()
        assert len(subjects) == 3

    @pytest.mark.asyncio
    async def test_update_subject(self, db_session: AsyncSession):
        """Дисциплина успешно обновляется."""
        repo = SubjectRepository(db_session)
        subject = await repo.create("Старое название")
        await db_session.flush()

        updated = await repo.update(subject.id, title="Новое название")
        assert updated.title == "Новое название"

    @pytest.mark.asyncio
    async def test_update_to_duplicate(self, db_session: AsyncSession):
        """Исключение при обновлении до дубликата."""
        repo = SubjectRepository(db_session)
        await repo.create("Существующий")
        subject = await repo.create("Другой")
        await db_session.flush()

        with pytest.raises(DuplicateEntityError):
            await repo.update(subject.id, title="Существующий")

    @pytest.mark.asyncio
    async def test_delete_subject(self, db_session: AsyncSession):
        """Дисциплина успешно удаляется."""
        repo = SubjectRepository(db_session)
        subject = await repo.create("Удаляемый предмет")
        await db_session.flush()

        await repo.delete(subject.id)
        result = await repo.get_by_id(subject.id)
        assert result is None

    @pytest.mark.asyncio
    async def test_exists_by_title(self, db_session: AsyncSession):
        """Проверка существования по названию."""
        repo = SubjectRepository(db_session)
        await repo.create("Существующий предмет")
        await db_session.flush()

        assert await repo.exists_by_title("Существующий предмет") is True
        assert await repo.exists_by_title("Несуществующий") is False


class TestGradeRepository:
    """Тесты GradeRepository."""

    @pytest.mark.asyncio
    async def test_create_grade(self, db_session: AsyncSession):
        """Оценка успешно создаётся."""
        student_repo = StudentRepository(db_session)
        subject_repo = SubjectRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        subject = await subject_repo.create("Предмет")
        await db_session.flush()

        grade = await grade_repo.create(
            student_id=student.id,
            subject_id=subject.id,
            score=90.0,
            assigned_date=date(2025, 2, 1),
        )

        assert grade.id is not None
        assert grade.score == 90.0

    @pytest.mark.asyncio
    async def test_get_by_student(self, db_session: AsyncSession):
        """Получение оценок студента."""
        student_repo = StudentRepository(db_session)
        subject_repo = SubjectRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        subject1 = await subject_repo.create("Предмет 1")
        subject2 = await subject_repo.create("Предмет 2")
        await db_session.flush()

        await grade_repo.create(student.id, subject1.id, 80.0, date(2025, 1, 10))
        await grade_repo.create(student.id, subject2.id, 90.0, date(2025, 1, 15))
        await db_session.flush()

        grades = await grade_repo.get_by_student(student.id)
        assert len(grades) == 2

    @pytest.mark.asyncio
    async def test_get_by_student_with_filters(self, db_session: AsyncSession):
        """Фильтрация оценок студента по предмету и датам."""
        student_repo = StudentRepository(db_session)
        subject_repo = SubjectRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        subject1 = await subject_repo.create("Предмет 1")
        subject2 = await subject_repo.create("Предмет 2")
        await db_session.flush()

        await grade_repo.create(student.id, subject1.id, 80.0, date(2025, 1, 10))
        await grade_repo.create(student.id, subject1.id, 85.0, date(2025, 1, 20))
        await grade_repo.create(student.id, subject2.id, 90.0, date(2025, 2, 1))
        await db_session.flush()

        # Фильтр по предмету
        grades = await grade_repo.get_by_student(student.id, subject_id=subject1.id)
        assert len(grades) == 2

        # Фильтр по датам
        grades = await grade_repo.get_by_student(
            student.id,
            date_from=date(2025, 1, 15),
            date_to=date(2025, 1, 31),
        )
        assert len(grades) == 1
        assert grades[0].score == 85.0

    @pytest.mark.asyncio
    async def test_calculate_average(self, db_session: AsyncSession):
        """Расчёт среднего балла."""
        student_repo = StudentRepository(db_session)
        subject_repo = SubjectRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        subject = await subject_repo.create("Предмет")
        await db_session.flush()

        await grade_repo.create(student.id, subject.id, 80.0, date(2025, 1, 10))
        await grade_repo.create(student.id, subject.id, 90.0, date(2025, 1, 15))
        await grade_repo.create(student.id, subject.id, 100.0, date(2025, 1, 20))
        await db_session.flush()

        avg = await grade_repo.calculate_average(student_id=student.id)
        assert avg == 90.0

    @pytest.mark.asyncio
    async def test_calculate_average_no_grades(self, db_session: AsyncSession):
        """Средний балл возвращается None, если оценок нет."""
        student_repo = StudentRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        await db_session.flush()

        avg = await grade_repo.calculate_average(student_id=student.id)
        assert avg is None

    @pytest.mark.asyncio
    async def test_update_grade(self, db_session: AsyncSession):
        """Оценка успешно обновляется."""
        student_repo = StudentRepository(db_session)
        subject_repo = SubjectRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        subject = await subject_repo.create("Предмет")
        await db_session.flush()

        grade = await grade_repo.create(student.id, subject.id, 80.0, date(2025, 1, 10))
        await db_session.flush()

        updated = await grade_repo.update(
            grade.id, score=95.0, assigned_date=date(2025, 1, 15)
        )
        assert updated.score == 95.0
        assert updated.assigned_date == date(2025, 1, 15)

    @pytest.mark.asyncio
    async def test_delete_grade(self, db_session: AsyncSession):
        """Оценка успешно удаляется."""
        student_repo = StudentRepository(db_session)
        subject_repo = SubjectRepository(db_session)
        grade_repo = GradeRepository(db_session)

        student = await student_repo.create("Студент", "ИТ-21")
        subject = await subject_repo.create("Предмет")
        await db_session.flush()

        grade = await grade_repo.create(student.id, subject.id, 80.0, date(2025, 1, 10))
        await db_session.flush()

        await grade_repo.delete(grade.id)
        result = await grade_repo.get_by_id(grade.id)
        assert result is None
