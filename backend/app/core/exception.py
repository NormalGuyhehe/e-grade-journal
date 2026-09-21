"""
Доменные исключения приложения.
Сервисы и репозитории кидают эти исключения, API-слой ловит и преобразует в HTTP-подобные ответы.
"""


class AppError(Exception):
    """Базовое исключение приложения."""

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class EntityNotFoundError(AppError):
    """Сущность не найдена."""

    def __init__(self, entity_name: str, entity_id: int | str):
        super().__init__(
            f"{entity_name} с идентификатором {entity_id} не найден",
            details={"entity": entity_name, "id": entity_id},
        )


class DuplicateEntityError(AppError):
    """Попытка создать дубликат сущности."""

    def __init__(self, entity_name: str, field: str, value: str):
        super().__init__(
            f"{entity_name} с {field}= value уже существует",
            details={"entity": entity_name, "field": field, "value": value},
        )


class ValidationError(AppError):
    """Ошибка валидации бизнес-правил."""

    def __init__(self, message: str, field: str | None = None):
        super().__init__(message, details={"field": field} if field else {})


class InvalidOperationError(AppError):
    """Недопустимая операция (например, удаление студента с оценками)."""

    pass


class DatabaseError(AppError):
    """Ошибка базы данных (обёртка над SQLAlchemyError)."""

    def __init__(self, message: str, original_error: Exception | None = None):
        super().__init__(
            message,
            details={"original": str(original_error) if original_error else None},
        )
        self.original_error = original_error
