"""Pydantic-схемы для аналитики и отчётов."""

from datetime import date

from pydantic import BaseModel, Field


class AnalyticsRequest(BaseModel):
    """Параметры запроса аналитики."""

    group_name: str | None = Field(default=None, description="Фильтр по группе")
    subject_id: int | None = Field(default=None, description="Фильтр по предмету")
    date_from: date | None = Field(default=None, description="Начало периода")
    date_to: date | None = Field(default=None, description="Конец периода")


class StudentAverage(BaseModel):
    """Средний балл студента."""

    student_id: int
    student_name: str
    group_name: str
    average_score: float = Field(..., description="Средний балл (2 знака)")
    total_grades: int = Field(..., description="Количество оценок")


class SubjectAverage(BaseModel):
    """Средний балл по дисциплине."""

    subject_id: int
    subject_title: str
    average_score: float
    total_grades: int


class ReportResponse(BaseModel):
    """Полный отчёт (соответствует диаграмме Джексона)."""

    group_name: str
    period_from: date | None
    period_to: date | None
    student_averages: list[StudentAverage]
    subject_averages: list[SubjectAverage]
    group_average: float | None = Field(
        default=None, description="Общий средний балл группы"
    )
