"""
Протоколы (интерфейсы) для репозиториев и Unit of Work.
"""

from datetime import date
from typing import Protocol, runtime_checkable

from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade


@runtime_checkable
class IStudentRepository(Protocol):
    async def get_by_id(self, student_id: int) -> Student | None: ...
    async def get_all(self, group_name: str | None = None) -> list[Student]: ...
    async def create(self, full_name: str, group_name: str) -> Student: ...
    async def update(
        self, student_id: int, full_name: str | None, group_name: str | None
    ) -> Student: ...
    async def delete(self, student_id: int) -> None: ...


@runtime_checkable
class ISubjectRepository(Protocol):
    async def get_by_id(self, subject_id: int) -> Subject | None: ...
    async def get_all(self) -> list[Subject]: ...
    async def create(self, title: str) -> Subject: ...
    async def update(self, subject_id: int, title: str | None) -> Subject: ...
    async def delete(self, subject_id: int) -> None: ...
    async def exists_by_title(self, title: str) -> bool: ...


@runtime_checkable
class IGradeRepository(Protocol):
    async def get_by_id(self, grade_id: int) -> Grade | None: ...
    async def get_by_student(
        self,
        student_id: int,
        subject_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Grade]: ...
    async def get_by_subject(
        self,
        subject_id: int,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Grade]: ...
    async def get_all(
        self,
        group_name: str | None = None,
        subject_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Grade]: ...
    async def create(
        self, student_id: int, subject_id: int, score: float, assigned_date: date
    ) -> Grade: ...
    async def update(
        self,
        grade_id: int,
        score: float | None = None,
        assigned_date: date | None = None,
    ) -> Grade: ...
    async def delete(self, grade_id: int) -> None: ...
    async def calculate_average(
        self,
        student_id: int | None = None,
        subject_id: int | None = None,
        group_name: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> float | None: ...


@runtime_checkable
class IUnitOfWork(Protocol):
    students: IStudentRepository
    subjects: ISubjectRepository
    grades: IGradeRepository

    async def __aenter__(self) -> "IUnitOfWork": ...
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...
