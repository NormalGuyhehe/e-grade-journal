"""Базовый класс для всех ORM-моделей."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Декларативная база SQLAlchemy 2.0.
    Все модели наследуются от этого класса.
    """

    pass
