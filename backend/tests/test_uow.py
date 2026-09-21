"""
Тесты Unit of Work.
Проверяет управление транзакциями, commit, rollback.
"""

import pytest

from app.composition import Application


class TestUnitOfWork:
    """Тесты Unit of Work."""

    @pytest.mark.asyncio
    async def test_commit_on_success(self, app: Application):
        """Транзакция коммитится при успешном завершении."""
        uow = app.create_uow()

        async with uow:
            student = await uow.students.create("Тестовый студент", "ИТ-21")

        async with app.create_uow() as uow2:
            fetched = await uow2.students.get_by_id(student.id)
            assert fetched is not None
            assert fetched.full_name == "Тестовый студент"

    @pytest.mark.asyncio
    async def test_rollback_on_exception(self, app: Application):
        """Транзакция откатывается при исключении."""
        uow = app.create_uow()

        try:
            async with uow:
                student = await uow.students.create("Тестовый студент", "ИТ-21")
                raise ValueError("Искусственное исключение")
        except ValueError:
            pass

        async with app.create_uow() as uow2:
            fetched = await uow2.students.get_by_id(student.id)
            assert fetched is None

    @pytest.mark.asyncio
    async def test_explicit_commit(self, app: Application):
        """Явный вызов commit."""
        uow = app.create_uow()

        async with uow:
            student = await uow.students.create("Тестовый студент", "ИТ-21")
            await uow.commit()

        async with app.create_uow() as uow2:
            fetched = await uow2.students.get_by_id(student.id)
            assert fetched is not None

    @pytest.mark.asyncio
    async def test_explicit_rollback(self, app: Application):
        """Явный вызов rollback."""
        uow = app.create_uow()

        async with uow:
            student = await uow.students.create("Тестовый студент", "ИТ-21")
            await uow.rollback()

        async with app.create_uow() as uow2:
            fetched = await uow2.students.get_by_id(student.id)
            assert fetched is None

    @pytest.mark.asyncio
    async def test_multiple_operations(self, app: Application):
        """Несколько операций в одной транзакции."""
        uow = app.create_uow()

        async with uow:
            student1 = await uow.students.create("Студент 1", "ИТ-21")
            student2 = await uow.students.create("Студент 2", "ИТ-22")
            subject = await uow.subjects.create("Предмет")

        async with app.create_uow() as uow2:
            students = await uow2.students.get_all()
            subjects = await uow2.subjects.get_all()

            assert len(students) == 2
            assert len(subjects) == 1
