"""
IPC API для pywebview.
Все методы строго синхронные. Асинхронность внутри через asyncio.run().
"""

import asyncio
import csv
import io
from datetime import date

from app.core.uow import SQLAlchemyUnitOfWork
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.grade_service import GradeService
from app.schemas.student import StudentCreate, StudentUpdate
from app.schemas.subject import SubjectCreate, SubjectUpdate
from app.schemas.grade import GradeCreate, GradeUpdate


class Api:
    def __init__(self, uow_factory):
        self._uow_factory = uow_factory
        self._student_service = StudentService(self._uow_factory)
        self._subject_service = SubjectService(self._uow_factory)
        self._grade_service = GradeService(self._uow_factory)

    def _run(self, coro):
        """Запускает корутину в новом event loop."""
        return asyncio.run(coro)

    # --- Студенты ---
    def get_students(self, group_name: str | None = None):
        return self._run(self._get_students_async(group_name))

    async def _get_students_async(self, group_name):
        students = await self._student_service.get_all_students(group_name)
        return [s.model_dump(mode="json") for s in students]

    def get_student(self, student_id: int):
        return self._run(self._get_student_async(student_id))

    async def _get_student_async(self, student_id):
        student = await self._student_service.get_student(student_id)
        return student.model_dump(mode="json")

    def create_student(self, data: dict):
        return self._run(self._create_student_async(data))

    async def _create_student_async(self, data):
        schema = StudentCreate(**data)
        student = await self._student_service.create_student(schema)
        return student.model_dump(mode="json")

    def update_student(self, student_id: int, data: dict):
        return self._run(self._update_student_async(student_id, data))

    async def _update_student_async(self, student_id, data):
        schema = StudentUpdate(**data)
        student = await self._student_service.update_student(student_id, schema)
        return student.model_dump(mode="json")

    def delete_student(self, student_id: int):
        return self._run(self._delete_student_async(student_id))

    async def _delete_student_async(self, student_id):
        await self._student_service.delete_student(student_id)
        return {"success": True}

    # --- Дисциплины ---
    def get_subjects(self):
        return self._run(self._get_subjects_async())

    async def _get_subjects_async(self):
        subjects = await self._subject_service.get_all_subjects()
        return [s.model_dump(mode="json") for s in subjects]

    def create_subject(self, data: dict):
        return self._run(self._create_subject_async(data))

    async def _create_subject_async(self, data):
        schema = SubjectCreate(**data)
        subject = await self._subject_service.create_subject(schema)
        return subject.model_dump(mode="json")

    def update_subject(self, subject_id: int, data: dict):
        return self._run(self._update_subject_async(subject_id, data))

    async def _update_subject_async(self, subject_id, data):
        schema = SubjectUpdate(**data)
        subject = await self._subject_service.update_subject(subject_id, schema)
        return subject.model_dump(mode="json")

    def delete_subject(self, subject_id: int):
        return self._run(self._delete_subject_async(subject_id))

    async def _delete_subject_async(self, subject_id):
        await self._subject_service.delete_subject(subject_id)
        return {"success": True}

    # --- Оценки ---
    def get_grades(
        self,
        student_id: int | None = None,
        subject_id: int | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ):
        return self._run(
            self._get_grades_async(student_id, subject_id, date_from, date_to)
        )

    async def _get_grades_async(self, student_id, subject_id, date_from, date_to):
        df = date.fromisoformat(date_from) if date_from else None
        dt = date.fromisoformat(date_to) if date_to else None

        if student_id:
            grades = await self._grade_service.get_grades_by_student(
                student_id, subject_id, df, dt
            )
        else:
            grades = await self._grade_service.get_all_grades(
                subject_id=subject_id, date_from=df, date_to=dt
            )
        return [g.model_dump(mode="json") for g in grades]

    def create_grade(self, data: dict):
        return self._run(self._create_grade_async(data))

    async def _create_grade_async(self, data):
        schema = GradeCreate(**data)
        grade = await self._grade_service.create_grade(schema)
        return grade.model_dump(mode="json")

    def delete_grade(self, grade_id: int):
        return self._run(self._delete_grade_async(grade_id))

    async def _delete_grade_async(self, grade_id):
        await self._grade_service.delete_grade(grade_id)
        return {"success": True}

    # --- Аналитика ---
    def get_student_average(self, student_id: int, subject_id: int | None = None):
        return self._run(self._get_student_average_async(student_id, subject_id))

    async def _get_student_average_async(self, student_id, subject_id):
        avg = await self._grade_service.calculate_student_average(
            student_id, subject_id
        )
        return avg.model_dump(mode="json")

    def get_subject_average(
        self, subject_id: int, date_from: str | None = None, date_to: str | None = None
    ):
        return self._run(
            self._get_subject_average_async(subject_id, date_from, date_to)
        )

    async def _get_subject_average_async(self, subject_id, date_from, date_to):
        df = date.fromisoformat(date_from) if date_from else None
        dt = date.fromisoformat(date_to) if date_to else None
        avg = await self._grade_service.calculate_subject_average(subject_id, df, dt)
        return avg.model_dump(mode="json")

    def generate_report(
        self, group_name: str, date_from: str | None = None, date_to: str | None = None
    ):
        return self._run(self._generate_report_async(group_name, date_from, date_to))

    async def _generate_report_async(self, group_name, date_from, date_to):
        df = date.fromisoformat(date_from) if date_from else None
        dt = date.fromisoformat(date_to) if date_to else None
        report = await self._grade_service.generate_report(group_name, df, dt)
        return report.model_dump(mode="json")

    # --- Экспорт ---
    def export_report_csv(
        self, group_name: str, date_from: str | None = None, date_to: str | None = None
    ):
        """Экспорт отчета в CSV (возвращает строку)."""

        async def _export():
            df = date.fromisoformat(date_from) if date_from else None
            dt = date.fromisoformat(date_to) if date_to else None
            report = await self._grade_service.generate_report(group_name, df, dt)

            output = io.StringIO()
            writer = csv.writer(output, delimiter=";", lineterminator="\n")

            writer.writerow(["Отчет по группе", group_name])
            writer.writerow([])

            writer.writerow(["ФИО", "Группа", "Средний балл", "Количество оценок"])
            for s in report.student_averages:
                writer.writerow(
                    [s.student_name, s.group_name, s.average_score, s.total_grades]
                )

            writer.writerow([])

            writer.writerow(["Дисциплина", "Средний балл", "Количество оценок"])
            for s in report.subject_averages:
                writer.writerow([s.subject_title, s.average_score, s.total_grades])

            return output.getvalue()

        return self._run(_export())
