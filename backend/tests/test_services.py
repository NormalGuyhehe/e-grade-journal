"""
Тесты сервисов: StudentService, SubjectService, GradeService.
Проверяет бизнес-логику, обработку ошибок, формирование отчётов.
"""

from datetime import date

import pytest

from app.core.exceptions import EntityNotFoundError, ValidationError
from app.schemas.student import StudentCreate, StudentUpdate
from app.schemas.subject import SubjectCreate, SubjectUpdate
from app.schemas.grade import GradeCreate, GradeUpdate


class TestStudentService:
    """Тесты StudentService."""

    @pytest.mark.asyncio
    async def test_create_student(self, student_service):
        """Студент успешно создаётся."""
        data = StudentCreate(full_name="Иванов Иван", group_name="ИТ-21")
        student = await student_service.create_student(data)

        assert student.id is not None
        assert student.full_name == "Иванов Иван"
        assert student.group_name == "ИТ-21"

    @pytest.mark.asyncio
    async def test_get_student(self, student_service):
        """Студент успешно получается по ID."""
        data = StudentCreate(full_name="Петров Пётр", group_name="ИТ-22")
        created = await student_service.create_student(data)

        fetched = await student_service.get_student(created.id)
        assert fetched.id == created.id
        assert fetched.full_name == "Петров Пётр"

    @pytest.mark.asyncio
    async def test_get_student_not_found(self, student_service):
        """Исключение при получении несуществующего студента."""
        with pytest.raises(EntityNotFoundError):
            await student_service.get_student(99999)

    @pytest.mark.asyncio
    async def test_get_all_students(self, student_service):
        """Получение всех студентов."""
        await student_service.create_student(
            StudentCreate(full_name="Студент 1", group_name="ИТ-21")
        )
        await student_service.create_student(
            StudentCreate(full_name="Студент 2", group_name="ИТ-22")
        )

        students = await student_service.get_all_students()
        assert len(students) == 2

    @pytest.mark.asyncio
    async def test_update_student(self, student_service):
        """Студент успешно обновляется."""
        created = await student_service.create_student(
            StudentCreate(full_name="Старое имя", group_name="ИТ-21")
        )

        updated = await student_service.update_student(
            created.id,
            StudentUpdate(full_name="Новое имя"),
        )
        assert updated.full_name == "Новое имя"
        assert updated.group_name == "ИТ-21"

    @pytest.mark.asyncio
    async def test_delete_student(self, student_service):
        """Студент успешно удаляется."""
        created = await student_service.create_student(
            StudentCreate(full_name="Удаляемый", group_name="ИТ-21")
        )

        await student_service.delete_student(created.id)

        with pytest.raises(EntityNotFoundError):
            await student_service.get_student(created.id)


class TestSubjectService:
    """Тесты SubjectService."""

    @pytest.mark.asyncio
    async def test_create_subject(self, subject_service):
        """Дисциплина успешно создаётся."""
        data = SubjectCreate(title="Математика")
        subject = await subject_service.create_subject(data)

        assert subject.id is not None
        assert subject.title == "Математика"

    @pytest.mark.asyncio
    async def test_get_subject(self, subject_service):
        """Дисциплина успешно получается по ID."""
        created = await subject_service.create_subject(SubjectCreate(title="Физика"))
        fetched = await subject_service.get_subject(created.id)

        assert fetched.id == created.id
        assert fetched.title == "Физика"

    @pytest.mark.asyncio
    async def test_get_all_subjects(self, subject_service):
        """Получение всех дисциплин."""
        await subject_service.create_subject(SubjectCreate(title="Предмет 1"))
        await subject_service.create_subject(SubjectCreate(title="Предмет 2"))

        subjects = await subject_service.get_all_subjects()
        assert len(subjects) == 2

    @pytest.mark.asyncio
    async def test_update_subject(self, subject_service):
        """Дисциплина успешно обновляется."""
        created = await subject_service.create_subject(SubjectCreate(title="Старое"))
        updated = await subject_service.update_subject(
            created.id,
            SubjectUpdate(title="Новое"),
        )

        assert updated.title == "Новое"

    @pytest.mark.asyncio
    async def test_delete_subject(self, subject_service):
        """Дисциплина успешно удаляется."""
        created = await subject_service.create_subject(SubjectCreate(title="Удаляемый"))
        await subject_service.delete_subject(created.id)

        with pytest.raises(EntityNotFoundError):
            await subject_service.get_subject(created.id)


class TestGradeService:
    """Тесты GradeService."""

    @pytest.mark.asyncio
    async def test_create_grade(self, grade_service, sample_student, sample_subject):
        """Оценка успешно создаётся."""
        data = GradeCreate(
            student_id=sample_student.id,
            subject_id=sample_subject.id,
            score=85.0,
            assigned_date=date(2025, 1, 15),
        )
        grade = await grade_service.create_grade(data)

        assert grade.id is not None
        assert grade.score == 85.0
        assert grade.student_name == sample_student.full_name
        assert grade.subject_title == sample_subject.title

    @pytest.mark.asyncio
    async def test_create_grade_invalid_student(self, grade_service, sample_subject):
        """Исключение при создании оценки с несуществующим студентом."""
        data = GradeCreate(
            student_id=99999,
            subject_id=sample_subject.id,
            score=85.0,
            assigned_date=date(2025, 1, 15),
        )

        with pytest.raises(ValidationError):
            await grade_service.create_grade(data)

    @pytest.mark.asyncio
    async def test_create_grade_invalid_subject(self, grade_service, sample_student):
        """Исключение при создании оценки с несуществующим предметом."""
        data = GradeCreate(
            student_id=sample_student.id,
            subject_id=99999,
            score=85.0,
            assigned_date=date(2025, 1, 15),
        )

        with pytest.raises(ValidationError):
            await grade_service.create_grade(data)

    @pytest.mark.asyncio
    async def test_calculate_student_average(
        self, grade_service, sample_student, sample_subject
    ):
        """Расчёт среднего балла студента."""
        # Создаём несколько оценок
        for score in [80.0, 90.0, 100.0]:
            await grade_service.create_grade(
                GradeCreate(
                    student_id=sample_student.id,
                    subject_id=sample_subject.id,
                    score=score,
                    assigned_date=date(2025, 1, 15),
                )
            )

        avg = await grade_service.calculate_student_average(sample_student.id)
        assert avg.average_score == 90.0
        assert avg.total_grades == 3

    @pytest.mark.asyncio
    async def test_calculate_subject_average(
        self, grade_service, sample_student, sample_subject
    ):
        """Расчёт среднего балла по предмету."""
        # Создаём несколько оценок
        for score in [70.0, 80.0, 90.0]:
            await grade_service.create_grade(
                GradeCreate(
                    student_id=sample_student.id,
                    subject_id=sample_subject.id,
                    score=score,
                    assigned_date=date(2025, 1, 15),
                )
            )

        avg = await grade_service.calculate_subject_average(sample_subject.id)
        assert avg.average_score == 80.0
        assert avg.total_grades == 3

    @pytest.mark.asyncio
    async def test_generate_report(
        self, grade_service, student_service, subject_service
    ):
        """Формирование сводного отчёта."""
        # Создаём студентов и предметы
        student1 = await student_service.create_student(
            StudentCreate(full_name="Студент 1", group_name="ИТ-21")
        )
        student2 = await student_service.create_student(
            StudentCreate(full_name="Студент 2", group_name="ИТ-21")
        )
        subject = await subject_service.create_subject(SubjectCreate(title="Предмет"))

        # Создаём оценки
        await grade_service.create_grade(
            GradeCreate(
                student_id=student1.id,
                subject_id=subject.id,
                score=80.0,
                assigned_date=date(2025, 1, 15),
            )
        )
        await grade_service.create_grade(
            GradeCreate(
                student_id=student2.id,
                subject_id=subject.id,
                score=90.0,
                assigned_date=date(2025, 1, 15),
            )
        )

        # Формируем отчёт
        report = await grade_service.generate_report("ИТ-21")

        assert report.group_name == "ИТ-21"
        assert len(report.student_averages) == 2
        assert len(report.subject_averages) == 1
        assert report.group_average == 85.0
