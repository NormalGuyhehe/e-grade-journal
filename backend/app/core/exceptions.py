"""
Доменные исключения приложения.
"""


class AppError(Exception):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class EntityNotFoundError(AppError):
    def __init__(self, entity_name: str, entity_id: int | str):
        super().__init__(
            f"{entity_name} с ID {entity_id} не найден",
            {"entity": entity_name, "id": entity_id},
        )


class DuplicateEntityError(AppError):
    def __init__(self, entity_name: str, field: str, value: str):
        super().__init__(
            f"{entity_name} с {field}='{value}' уже существует",
            {"entity": entity_name, "field": field, "value": value},
        )


class ValidationError(AppError):
    def __init__(self, message: str, field: str | None = None):
        super().__init__(message, {"field": field} if field else {})


class DatabaseError(AppError):
    def __init__(self, message: str, original_error: Exception | None = None):
        super().__init__(
            message, {"original": str(original_error) if original_error else None}
        )
        self.original_error = original_error
