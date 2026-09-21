"""Реализации репозиториев."""

from app.repositories.student import StudentRepository
from app.repositories.subject import SubjectRepository
from app.repositories.grade import GradeRepository

__all__ = ["StudentRepository", "SubjectRepository", "GradeRepository"]
