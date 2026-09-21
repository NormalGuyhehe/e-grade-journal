"""ORM-модель «Учебная дисциплина»."""

from typing import List, TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.grade import Grade


class Subject(Base):
    """
    Учебная дисциплина (предмет).

    Attributes:
        id: Первичный ключ.
        title: Наименование дисциплины (2–100 символов).
        grades: Связь «один-ко-многим» с оценками.
    """

    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    # Связи
    grades: Mapped[List["Grade"]] = relationship(
        back_populates="subject",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Subject(id={self.id}, title={self.title!r})>"
