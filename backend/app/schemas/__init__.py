"""Pydantic v2 схемы для валидации и сериализации данных."""

from app.schemas.student import (
    StudentCreate,
    StudentUpdate,
    StudentRead,
    StudentListResponse,
)
from app.schemas.subject import (
    SubjectCreate,
    SubjectUpdate,
    SubjectRead,
    SubjectListResponse,
)
from app.schemas.grade import (
    GradeCreate,
    GradeUpdate,
    GradeRead,
    GradeListResponse,
)
from app.schemas.analytics import (
    AnalyticsRequest,
    StudentAverage,
    SubjectAverage,
    ReportResponse,
)

__all__ = [
    "StudentCreate",
    "StudentUpdate",
    "StudentRead",
    "StudentListResponse",
    "SubjectCreate",
    "SubjectUpdate",
    "SubjectRead",
    "SubjectListResponse",
    "GradeCreate",
    "GradeUpdate",
    "GradeRead",
    "GradeListResponse",
    "AnalyticsRequest",
    "StudentAverage",
    "SubjectAverage",
    "ReportResponse",
]
