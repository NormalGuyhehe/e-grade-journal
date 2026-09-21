"""Pydantic-схемы для сущности «Оценка»."""

from datetime import date

from pydantic import BaseModel, Field, ConfigDict


class GradeCreate(BaseModel):
    """Схема создания оценки."""

    student_id: int = Field(..., gt=0, description="ID студента")
    subject_id: int = Field(..., gt=0, description="ID дисциплины")
    score: float = Field(
        ...,
        ge=1.0,
        le=100.0,
        description="Балл (1.00 – 100.00)",
        examples=[85.5],
    )
    assigned_date: date = Field(
        ...,
        description="Дата выставления (YYYY-MM-DD)",
        examples=["2025-01-15"],
    )


class GradeUpdate(BaseModel):
    """Схема обновления оценки (все поля опциональны)."""

    score: float | None = Field(default=None, ge=1.0, le=100.0)
    assigned_date: date | None = None


class GradeRead(BaseModel):
    """Схема чтения оценки с расширенной информацией."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    subject_id: int
    score: float
    assigned_date: date

    # Денормализованные поля для удобства UI
    student_name: str | None = None
    subject_title: str | None = None


class GradeListResponse(BaseModel):
    """Обёртка для списка оценок."""

    total: int
    items: list[GradeRead]
