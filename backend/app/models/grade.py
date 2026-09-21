"""ORM-модель «Оценка»."""

from datetime import date

from sqlalchemy import ForeignKey, Numeric, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.student import Student
from app.models.subject import Subject


class Grade(Base):
    """
    Запись об оценке студента по предмету.

    Attributes:
        id: Первичный ключ.
        student_id: Внешний ключ на students.id.
        subject_id: Внешний ключ на subjects.id.
        score: Балл (1.00 – 100.00, точность до 2 знаков).
        assigned_date: Дата выставления оценки (ISO 8601).
    """

    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Внешние ключи
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Данные
    score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    assigned_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    # Связи
    student: Mapped["Student"] = relationship(back_populates="grades")
    subject: Mapped["Subject"] = relationship(back_populates="grades")

    def __repr__(self) -> str:
        return (
            f"<Grade(id={self.id}, student_id={self.student_id}, "
            f"subject_id={self.subject_id}, score={self.score}, "
            f"date={self.assigned_date})>"
        )
