"""
Конфигурация приложения.
Путь к БД привязан к папке backend/ — независимо от рабочей директории.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Абсолютный путь к папке backend/
BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Глобальные настройки приложения ЭЖО."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        env_prefix="EJO_",
        case_sensitive=False,
    )

    # ── База данных ──────────────────────────────────────────────
    # Привязан к backend/ через абсолютный путь — данные никогда не потеряются
    database_url: str = f"sqlite+aiosqlite:///{BACKEND_DIR / 'ejo_database.db'}"

    # ── Приложение ───────────────────────────────────────────────
    app_name: str = "Электронный журнал оценок"
    app_version: str = "1.0.0"
    debug: bool = True

    # ── Окно pywebview ──────────────────────────────────────────
    window_width: int = 1280
    window_height: int = 800
    window_title: str = "ЭЖО — Электронный журнал оценок"

    # ── Фронтенд ────────────────────────────────────────────────
    frontend_dir: Path = BACKEND_DIR.parent / "frontend" / "dist"

    @property
    def is_sqlite(self) -> bool:
        return "sqlite" in self.database_url


settings = Settings()