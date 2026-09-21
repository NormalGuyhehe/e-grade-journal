"""ORM-модель «Студент»."""

from typing import List, TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.grade import Grade


class Student(Base):
    """
    Студент учебного заведения.

    Attributes:
        id: Первичный ключ (автоинкремент).
        full_name: ФИО студента (2–150 символов).
        group_name: Название академической группы (1–20 символов).
        grades: Связь «один-ко-многим» с оценками.
    """

    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    group_name: Mapped[str] = mapped_column(String(20), nullable=False, index=True)

    # Связи
    grades: Mapped[List["Grade"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Student(id={self.id}, name={self.full_name!r}, group={self.group_name!r})>"
