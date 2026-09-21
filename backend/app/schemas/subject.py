"""Pydantic-схемы для сущности «Учебная дисциплина»."""

from pydantic import BaseModel, Field, ConfigDict


class SubjectCreate(BaseModel):
    """Схема создания дисциплины."""

    title: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Наименование дисциплины",
        examples=["Математический анализ"],
    )


class SubjectUpdate(BaseModel):
    """Схема обновления дисциплины."""

    title: str | None = Field(default=None, min_length=2, max_length=100)


class SubjectRead(BaseModel):
    """Схема чтения дисциплины."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class SubjectListResponse(BaseModel):
    """Обёртка для списка дисциплин."""

    total: int
    items: list[SubjectRead]
