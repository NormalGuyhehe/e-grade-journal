"""Тесты ORM-моделей: создание, связи, ограничения."""

from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade


@pytest.mark.asyncio
async def test_create_student(db_session: AsyncSession):
    """Студент успешно создаётся и читается."""
    student = Student(full_name="Иванов Иван", group_name="ИТ-21")
    db_session.add(student)
    await db_session.flush()

    result = await db_session.execute(select(Student).where(Student.id == student.id))
    fetched = result.scalar_one()

    assert fetched.full_name == "Иванов Иван"
    assert fetched.group_name == "ИТ-21"


@pytest.mark.asyncio
async def test_create_subject(db_session: AsyncSession):
    """Дисциплина успешно создаётся."""
    subject = Subject(title="Математика")
    db_session.add(subject)
    await db_session.flush()

    result = await db_session.execute(select(Subject).where(Subject.id == subject.id))
    fetched = result.scalar_one()

    assert fetched.title == "Математика"


@pytest.mark.asyncio
async def test_create_grade_with_relations(db_session: AsyncSession):
    """Оценка создаётся с привязкой к студенту и предмету."""
    student = Student(full_name="Петров Пётр", group_name="ИТ-21")
    subject = Subject(title="Физика")
    db_session.add_all([student, subject])
    await db_session.flush()

    grade = Grade(
        student_id=student.id,
        subject_id=subject.id,
        score=92.50,
        assigned_date=date(2025, 1, 15),
    )
    db_session.add(grade)
    await db_session.flush()

    result = await db_session.execute(select(Grade).where(Grade.id == grade.id))
    fetched = result.scalar_one()

    assert fetched.score == 92.50
    assert fetched.student.full_name == "Петров Пётр"
    assert fetched.subject.title == "Физика"


@pytest.mark.asyncio
async def test_cascade_delete_student(db_session: AsyncSession):
    """При удалении студента его оценки удаляются каскадно."""
    student = Student(full_name="Сидоров Сидор", group_name="ИТ-22")
    subject = Subject(title="Химия")
    db_session.add_all([student, subject])
    await db_session.flush()

    grade = Grade(
        student_id=student.id,
        subject_id=subject.id,
        score=75.0,
        assigned_date=date(2025, 2, 1),
    )
    db_session.add(grade)
    await db_session.flush()
    grade_id = grade.id

    # Удаляем студента
    await db_session.delete(student)
    await db_session.flush()

    # Оценка должна быть удалена
    result = await db_session.execute(select(Grade).where(Grade.id == grade_id))
    assert result.scalar_one_or_none() is None
