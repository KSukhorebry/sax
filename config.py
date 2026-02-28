"""Конфигурация приложения saxberd.

Переменные окружения распределены по категориям для удобства управления.
Все параметры могут быть установлены через переменные окружения (env).
"""
import os
from typing import Optional


class Config:
    """Базовая конфигурация приложения."""

    # ==================== Приложение ====================
    APP_NAME: str = "saxberd"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # ==================== Tilda Webhook ====================
    # Секрет для HMAC верификации webhook от Tilda
    TILDA_SECRET: Optional[str] = os.getenv("TILDA_SECRET")
    
    # ==================== Google Sheets ====================
    # Путь к файлу service account JSON
    GOOGLE_CREDENTIALS_PATH: Optional[str] = os.getenv("GOOGLE_CREDENTIALS_PATH", "https://docs.google.com/spreadsheets/d/1se9L4vAhbVQKwafj8QH3mjIYlqjCJmpgXsGWN6cU9cg/edit?gid=0#gid=0")
    # Или JSON строка напрямую в переменной окружения
    GOOGLE_CREDENTIALS_JSON: Optional[str] = os.getenv("GOOGLE_CREDENTIALS_JSON")
    # ID таблицы для получения дополнительных данных
    GOOGLE_SPREADSHEET_ID: Optional[str] = os.getenv("GOOGLE_SPREADSHEET_ID", "1se9L4vAhbVQKwafj8QH3mjIYlqjCJmpgXsGWN6cU9cg")
    # Диапазон ячеек для чтения (формат A1)
    GOOGLE_SHEET_RANGE: str = os.getenv("GOOGLE_SHEET_RANGE", "Sheet1!A:C")

    # ==================== Email (SMTP) ====================
    SMTP_HOST: str = os.getenv("SMTP_HOST", "localhost")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    # Адрес отправителя
    FROM_EMAIL: str = os.getenv("FROM_EMAIL", "noreply@example.com")

    # ==================== Telegram ====================
    # Токен Telegram бота
    TELEGRAM_BOT_TOKEN: Optional[str] = os.getenv("TELEGRAM_BOT_TOKEN")
    # ID чата для отправки уведомлений (можно список через запятую)
    TELEGRAM_CHAT_ID: Optional[str] = os.getenv("TELEGRAM_CHAT_ID")
    # Уровень логирования для отправки в Telegram (WARNING, ERROR, CRITICAL)
    TELEGRAM_LOG_LEVEL: str = os.getenv("TELEGRAM_LOG_LEVEL", "ERROR")

    # ==================== VK ====================
    # VK API token (для будущей поддержки)
    VK_API_TOKEN: Optional[str] = os.getenv("VK_API_TOKEN")
    # VK peer ID (user_id или group_id)
    VK_PEER_ID: Optional[str] = os.getenv("VK_PEER_ID")

    # ==================== Шаблоны ====================
    # Директория с Jinja2 шаблонами
    TEMPLATES_DIR: str = os.getenv("TEMPLATES_DIR", "./templates")

    # ==================== Веб-сервер ====================
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    WORKERS: int = int(os.getenv("WORKERS", "1"))

    # ==================== БД (для будущей поддержки) ====================
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")

    @classmethod
    def validate(cls) -> dict:
        """Проверить конфигурацию и вернуть статус (для диагностики).

        Returns:
            Dict с информацией о настроенных модулях.
        """
        status = {
            "app": {
                "name": cls.APP_NAME,
                "version": cls.APP_VERSION,
                "debug": cls.DEBUG,
                "log_level": cls.LOG_LEVEL,
            },
            "tilda": {"configured": bool(cls.TILDA_SECRET)},
            "google_sheets": {
                "configured": bool(
                    cls.GOOGLE_CREDENTIALS_PATH
                    or cls.GOOGLE_CREDENTIALS_JSON
                ),
                "spreadsheet_id": bool(cls.GOOGLE_SPREADSHEET_ID),
                "range": cls.GOOGLE_SHEET_RANGE,
            },
            "email": {
                "configured": bool(cls.SMTP_USER and cls.SMTP_PASSWORD),
                "host": cls.SMTP_HOST,
                "port": cls.SMTP_PORT,
                "from": cls.FROM_EMAIL,
            },
            "telegram": {"configured": bool(cls.TELEGRAM_BOT_TOKEN)},
            "vk": {"configured": bool(cls.VK_API_TOKEN)},
            "templates_dir": cls.TEMPLATES_DIR,
            "web": {
                "host": cls.HOST,
                "port": cls.PORT,
                "workers": cls.WORKERS,
            },
        }
        return status

    @classmethod
    def to_dict(cls) -> dict:
        """Преобразовать конфигурацию в словарь (для логирования).

        Returns:
            Dict всех публичных параметров конфигурации.
        """
        config_dict = {}
        for key in dir(cls):
            if not key.startswith("_") and key.isupper():
                value = getattr(cls, key)
                # Скрыть чувствительные данные
                if any(
                    secret in key.lower()
                    for secret in [
                        "secret",
                        "token",
                        "password",
                        "key",
                        "credentials",
                    ]
                ):
                    value = "***HIDDEN***" if value else None
                config_dict[key] = value
        return config_dict


class DevelopmentConfig(Config):
    """Конфигурация для разработки."""

    DEBUG = True
    LOG_LEVEL = "DEBUG"
    SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))  # MailHog по умолчанию


class ProductionConfig(Config):
    """Конфигурация для production."""

    DEBUG = False
    LOG_LEVEL = "INFO"


class TestingConfig(Config):
    """Конфигурация для тестирования."""

    DEBUG = True
    LOG_LEVEL = "DEBUG"
    TILDA_SECRET = "test-secret"
    GOOGLE_SPREADSHEET_ID = "test-id"
    SMTP_HOST = "localhost"
    SMTP_USER = "test@test.com"
    SMTP_PASSWORD = "test"
    FROM_EMAIL = "noreply@test.com"
    TELEGRAM_BOT_TOKEN = "1234567890:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefg"
    TEMPLATES_DIR = "./templates"


def get_config(env: Optional[str] = None) -> Config:
    """Получить объект конфигурации для текущего окружения.

    Args:
        env: Окружение ('development', 'production', 'testing').
            Если не указано, используется переменная окружения ENVIRONMENT.

    Returns:
        Объект конфигурации для выбранного окружения.
    """
    environment = (env or os.getenv("ENVIRONMENT", "development")).lower()

    config_map = {
        "development": DevelopmentConfig,
        "dev": DevelopmentConfig,
        "production": ProductionConfig,
        "prod": ProductionConfig,
        "testing": TestingConfig,
        "test": TestingConfig,
    }

    config_class = config_map.get(environment, DevelopmentConfig)
    return config_class()
