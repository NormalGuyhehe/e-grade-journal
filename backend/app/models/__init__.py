"""
ORM-модели базы данных.
Импортируем все модели здесь, чтобы Base.metadata знала о них
при вызове create_tables().
"""

from app.models.base import Base
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade

__all__ = ["Base", "Student", "Subject", "Grade"]
