"""
Сервис для управления оценками и аналитикой.
"""

from datetime import date

from app.core.exceptions import EntityNotFoundError, ValidationError
from app.core.uow import SQLAlchemyUnitOfWork
from app.schemas.grade import GradeCreate, GradeUpdate, GradeRead
from app.schemas.analytics import StudentAverage, SubjectAverage, ReportResponse


class GradeService:
    """Сервис для управления оценками и аналитикой."""

    def __init__(self, uow_factory):
        self._uow_factory = uow_factory

    async def get_grade(self, grade_id: int) -> GradeRead:
        """Получить оценку по ID."""
        async with self._uow_factory() as uow:
            grade = await uow.grades.get_by_id(grade_id)
            if grade is None:
                raise EntityNotFoundError("Оценка", grade_id)
            return await self._to_grade_read(grade, uow)

    async def get_grades_by_student(
        self,
        student_id: int,
        subject_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[GradeRead]:
        """Получить оценки студента с фильтрами."""
        async with self._uow_factory() as uow:
            grades = await uow.grades.get_by_student(
                student_id, subject_id, date_from, date_to
            )
            return [await self._to_grade_read(g, uow) for g in grades]

    async def get_all_grades(
        self,
        group_name: str | None = None,
        subject_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[GradeRead]:
        """Получить все оценки с фильтрами (для таблицы в журнале)."""
        async with self._uow_factory() as uow:
            grades = await uow.grades.get_all(
                group_name, subject_id, date_from, date_to
            )
            return [await self._to_grade_read(g, uow) for g in grades]

    async def create_grade(self, data: GradeCreate) -> GradeRead:
        """Создать оценку."""
        async with self._uow_factory() as uow:
            student = await uow.students.get_by_id(data.student_id)
            if student is None:
                raise ValidationError(
                    f"Студент с ID {data.student_id} не найден", "student_id"
                )

            subject = await uow.subjects.get_by_id(data.subject_id)
            if subject is None:
                raise ValidationError(
                    f"Дисциплина с ID {data.subject_id} не найдена", "subject_id"
                )

            grade = await uow.grades.create(
                data.student_id,
                data.subject_id,
                data.score,
                data.assigned_date,
            )
            await uow.commit()
            return await self._to_grade_read(grade, uow)

    async def update_grade(self, grade_id: int, data: GradeUpdate) -> GradeRead:
        """Обновить оценку."""
        async with self._uow_factory() as uow:
            grade = await uow.grades.update(
                grade_id,
                score=data.score,
                assigned_date=data.assigned_date,
            )
            await uow.commit()
            return await self._to_grade_read(grade, uow)

    async def delete_grade(self, grade_id: int) -> None:
        """Удалить оценку."""
        async with self._uow_factory() as uow:
            await uow.grades.delete(grade_id)
            await uow.commit()

    async def calculate_student_average(
        self,
        student_id: int,
        subject_id: int | None = None,
    ) -> StudentAverage:
        """Рассчитать средний балл студента."""
        async with self._uow_factory() as uow:
            student = await uow.students.get_by_id(student_id)
            if student is None:
                raise EntityNotFoundError("Студент", student_id)

            avg = await uow.grades.calculate_average(
                student_id=student_id, subject_id=subject_id
            )
            grades = await uow.grades.get_by_student(student_id, subject_id)

            return StudentAverage(
                student_id=student.id,
                student_name=student.full_name,
                group_name=student.group_name,
                average_score=round(avg, 2) if avg is not None else 0.0,
                total_grades=len(grades),
            )

    async def calculate_subject_average(
        self,
        subject_id: int,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> SubjectAverage:
        """Рассчитать средний балл по предмету."""
        async with self._uow_factory() as uow:
            subject = await uow.subjects.get_by_id(subject_id)
            if subject is None:
                raise EntityNotFoundError("Дисциплина", subject_id)

            avg = await uow.grades.calculate_average(
                subject_id=subject_id,
                date_from=date_from,
                date_to=date_to,
            )
            grades = await uow.grades.get_by_subject(subject_id, date_from, date_to)

            return SubjectAverage(
                subject_id=subject.id,
                subject_title=subject.title,
                average_score=round(avg, 2) if avg is not None else 0.0,
                total_grades=len(grades),
            )

    async def generate_report(
        self,
        group_name: str,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> ReportResponse:
        """Сформировать сводный отчёт по группе."""
        async with self._uow_factory() as uow:
            students = await uow.students.get_all(group_name)

            student_averages = []
            for student in students:
                avg = await uow.grades.calculate_average(
                    student_id=student.id,
                    date_from=date_from,
                    date_to=date_to,
                )
                grades = await uow.grades.get_by_student(
                    student.id,
                    date_from=date_from,
                    date_to=date_to,
                )
                student_averages.append(
                    StudentAverage(
                        student_id=student.id,
                        student_name=student.full_name,
                        group_name=student.group_name,
                        average_score=round(avg, 2) if avg is not None else 0.0,
                        total_grades=len(grades),
                    )
                )

            subjects = await uow.subjects.get_all()
            subject_averages = []
            for subject in subjects:
                avg = await uow.grades.calculate_average(
                    subject_id=subject.id,
                    date_from=date_from,
                    date_to=date_to,
                )
                grades = await uow.grades.get_by_subject(
                    subject.id,
                    date_from=date_from,
                    date_to=date_to,
                )
                if len(grades) > 0:
                    subject_averages.append(
                        SubjectAverage(
                            subject_id=subject.id,
                            subject_title=subject.title,
                            average_score=round(avg, 2) if avg is not None else 0.0,
                            total_grades=len(grades),
                        )
                    )

            group_avg = await uow.grades.calculate_average(
                group_name=group_name,
                date_from=date_from,
                date_to=date_to,
            )

            return ReportResponse(
                group_name=group_name,
                period_from=date_from,
                period_to=date_to,
                student_averages=student_averages,
                subject_averages=subject_averages,
                group_average=round(group_avg, 2) if group_avg is not None else None,
            )

    async def _to_grade_read(self, grade, uow) -> GradeRead:
        """Преобразовать ORM-модель в схему чтения."""
        student = await uow.students.get_by_id(grade.student_id)
        subject = await uow.subjects.get_by_id(grade.subject_id)

        return GradeRead(
            id=grade.id,
            student_id=grade.student_id,
            subject_id=grade.subject_id,
            score=float(grade.score),
            assigned_date=grade.assigned_date,
            student_name=student.full_name if student else None,
            subject_title=subject.title if subject else None,
        )
