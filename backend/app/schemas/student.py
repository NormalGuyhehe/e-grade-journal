"""Pydantic-схемы для сущности «Студент»."""

from pydantic import BaseModel, Field, ConfigDict


class StudentCreate(BaseModel):
    """Схема создания студента (входные данные)."""

    full_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
        description="ФИО студента",
        examples=["Иванов Иван Иванович"],
    )
    group_name: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Академическая группа",
        examples=["ИТ-21"],
    )


class StudentUpdate(BaseModel):
    """Схема обновления студента (все поля опциональны)."""

    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    group_name: str | None = Field(default=None, min_length=1, max_length=20)


class StudentRead(BaseModel):
    """Схема чтения студента (выходные данные)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    group_name: str


class StudentListResponse(BaseModel):
    """Обёртка для списка студентов."""

    total: int
    items: list[StudentRead]
