"""Отправка сообщений через Telegram Bot API."""
import os
import logging
from typing import Optional, List
from telegram import Bot
from telegram.error import TelegramError
import asyncio

logger = logging.getLogger(__name__)


class TelegramSender:
    """Отправка сообщений через Telegram Bot API."""

    def __init__(self, bot_token: Optional[str] = None):
        """Инициализация отправителя Telegram.

        Args:
            bot_token: Токен Telegram бота (env: TELEGRAM_BOT_TOKEN)
        """
        self.bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.bot = Bot(token=self.bot_token) if self.bot_token else None

    async def send_message(self, chat_id: str, text: str, parse_mode: str = "HTML") -> bool:
        """Отправить сообщение в чат Telegram.

        Args:
            chat_id: ID чата Telegram (ID пользователя или группы)
            text: Текст сообщения
            parse_mode: Режим разбора ('HTML' или 'Markdown')

        Returns:
            True если успешно отправлено, иначе False.
        """
        if not self.bot:
            logger.error("Telegram бот не настроен (отсутствует TELEGRAM_BOT_TOKEN)")
            return False

        try:
            await self.bot.send_message(
                chat_id=chat_id, text=text, parse_mode=parse_mode
            )
            logger.info("Сообщение отправлено в Telegram чат %s", chat_id)
            return True
        except TelegramError as e:
            logger.error("Ошибка при отправке сообщения в Telegram %s: %s", chat_id, e)
            return False
        except Exception as e:
            logger.error("Неожиданная ошибка при отправке сообщения в Telegram: %s", e)
            return False

    def send_message_sync(
        self, chat_id: str, text: str, parse_mode: str = "HTML"
    ) -> bool:
        """Отправить сообщение в Telegram чат (синхронный wrapper).

        Args:
            chat_id: ID чата Telegram
            text: Текст сообщения
            parse_mode: Режим разбора ('HTML' или 'Markdown')

        Returns:
            True если успешно отправлено, иначе False.
        """
        try:
            result = asyncio.run(self.send_message(chat_id, text, parse_mode))
            return result if result is not None else False
        except Exception as e:
            logger.error("Ошибка при отправке синхронного сообщения %s: %s", chat_id, e)
            return False

    async def send_bulk(
        self, chat_ids: List[str], text: str, parse_mode: str = "HTML"
    ) -> int:
        """Отправить сообщение нескольким чатам Telegram.

        Args:
            chat_ids: Список ID чатов
            text: Текст сообщения
            parse_mode: Режим разбора

        Returns:
            Количество успешно отправленных сообщений.
        """
        count = 0
        for chat_id in chat_ids:
            if await self.send_message(chat_id, text, parse_mode):
                count += 1
        return count

    def send_bulk_sync(
        self, chat_ids: List[str], text: str, parse_mode: str = "HTML"
    ) -> int:
        """Отправить сообщение нескольким чатам Telegram (синхронный wrapper).

        Args:
            chat_ids: Список ID чатов
            text: Текст сообщения
            parse_mode: Режим разбора

        Returns:
            Количество успешно отправленных сообщений.
        """
        try:
            return asyncio.run(self.send_bulk(chat_ids, text, parse_mode))
        except Exception as e:
            logger.error("Ошибка при отправке массовых сообщений в Telegram: %s", e)
            return 0
