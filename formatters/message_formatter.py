"""Модуль форматирования сообщений — преобразование структурированных данных в форматированные сообщения."""
import os
import logging
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, TemplateNotFound

logger = logging.getLogger(__name__)


class MessageFormatter:
    """Базовый форматер сообщений с использованием Jinja2 шаблонов."""

    def __init__(self, templates_dir: Optional[str] = None):
        """Инициализация форматера с директорией шаблонов.

        Args:
            templates_dir: Путь к папке шаблонов. Если не указан,
                использует переменную окружения TEMPLATES_DIR или папку ./templates
        """
        self.templates_dir = (
            templates_dir or os.getenv("TEMPLATES_DIR", "./templates")
        )

        if not os.path.exists(self.templates_dir):
            logger.warning("Папка шаблонов не найдена: %s", self.templates_dir)
            os.makedirs(self.templates_dir, exist_ok=True)

        self.env = Environment(loader=FileSystemLoader(self.templates_dir))

    def format_email(
        self, template_name: str, context: Dict[str, Any]
    ) -> Optional[Dict[str, str]]:
        """Форматирование email сообщения из шаблона.

        Args:
            template_name: Имя файла шаблона (напр., 'email_order.html')
            context: Dict с переменными для подстановки в шаблон

        Returns:
            Dict с ключами 'subject' и 'body', или None при ошибке.
        """
        try:
            template = self.env.get_template(template_name)
            body = template.render(context)

            # Try to extract subject from template (via comment or context)
            subject = context.get(
                "subject", f"Message from {context.get('from_name', 'System')}"
            )

            return {"subject": subject, "body": body}
        except TemplateNotFound:
            logger.error("Шаблон не найден: %s", template_name)
            return None
        except Exception as e:
            logger.error("Ошибка при форматировании email: %s", e)
            return None

    def format_sms(self, template_name: str, context: Dict[str, Any]) -> Optional[str]:
        """Форматирование SMS сообщения из шаблона.

        Args:
            template_name: Имя файла шаблона
            context: Dict с переменными для подстановки

        Returns:
            Отформатированная строка сообщения или None при ошибке.
        """
        try:
            template = self.env.get_template(template_name)
            return template.render(context)
        except Exception as e:
            logger.error("Ошибка при форматировании SMS: %s", e)
            return None

    def format_json(
        self, data: Dict[str, Any], pretty: bool = True
    ) -> Optional[str]:
        """Форматирование данных как JSON.

        Args:
            data: Dict для преобразования в JSON
            pretty: Если True, использует красивое форматирование

        Returns:
            JSON строка или None при ошибке.
        """
        import json

        try:
            kwargs = {"indent": 2} if pretty else {}
            return json.dumps(data, ensure_ascii=False, **kwargs)
        except Exception as e:
            logger.error("Ошибка при форматировании JSON: %s", e)
            return None

    def format_plain_text(
        self, template_name: str, context: Dict[str, Any]
    ) -> Optional[str]:
        """Форматирование простого текстового сообщения из шаблона.

        Args:
            template_name: Имя файла шаблона (.txt)
            context: Dict с переменными для подстановки

        Returns:
            Отформатированная строка сообщения или None при ошибке.
        """
        try:
            template = self.env.get_template(template_name)
            return template.render(context)
        except Exception as e:
            logger.error("Ошибка при форматировании простого текста: %s", e)
            return None
