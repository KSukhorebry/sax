"""
Обработчик логирования для отправки логов в Telegram.

Отправляет логи в Telegram Bot API с указанным уровнем логирования.
По умолчанию отправляет WARNING и выше (WARNING, ERROR, CRITICAL).
"""

import logging
import asyncio
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError


# Отображение уровней логирования на emoji для удобства
LEVEL_EMOJI = {
    "DEBUG": "🔍",
    "INFO": "ℹ️",
    "WARNING": "⚠️",
    "ERROR": "❌",
    "CRITICAL": "🚨",
}


class TelegramLogHandler(logging.Handler):
    """
    Обработчик логирования для отправки логов в Telegram.
    
    Отправляет логи в указанный Telegram чат через Bot API.
    Используется асинхронная отправка для неблокирующего логирования.
    
    Args:
        token: Telegram Bot API токен (для создания бота)
        chat_id: ID чата для отправки логов
        level: Минимальный уровень логирования для отправки (по умолчанию WARNING)
        bot: Готовый объект Bot (опционально, используется вместо token)
    """
    
    def __init__(
        self,
        token: Optional[str] = None,
        chat_id: Optional[int] = None,
        level: int = logging.WARNING,
        bot: Optional[Bot] = None,
    ):
        super().__init__(level)
        self.chat_id = chat_id
        
        if bot:
            self.bot = bot
        elif token:
            self.bot = Bot(token=token)
        else:
            raise ValueError(
                "Необходимо передать либо token, либо готовый объект bot"
            )
    
    def emit(self, record: logging.LogRecord) -> None:
        """
        Отправить лог в Telegram.
        
        Вызывается при установлении записи в логе с уровнем >= setLevel().
        Асинхронно отправляет сообщение в Telegram, не блокирует логирование.
        
        Args:
            record: Запись логирования (LogRecord)
        """
        try:
            # Получить уровень и emoji
            level_name = record.levelname
            emoji = LEVEL_EMOJI.get(level_name, "📝")
            
            # Форматировать сообщение
            message = self._format_message(record, emoji, level_name)
            
            # Отправить асинхронно (не блокировать основной поток)
            asyncio.create_task(self._send_message_async(message))
            
        except Exception as exc:
            # Не должны выбрасывать исключение из обработчика логирования
            # чтобы не нарушить нормальное логирование
            self.handleError(record)
    
    async def _send_message_async(self, message: str) -> None:
        """
        Отправить сообщение в Telegram асинхронно.
        
        Args:
            message: Текст сообщения для отправки
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode="HTML",
            )
        except TelegramError as exc:
            # Логировать ошибку Telegram без использования этого обработчика
            # чтобы избежать бесконечного цикла
            logging.getLogger(__name__).debug(
                f"Ошибка отправки лога в Telegram: {exc}"
            )
    
    def _format_message(self, record: logging.LogRecord, emoji: str, level: str) -> str:
        """
        Форматировать сообщение логирования для Telegram.
        
        Args:
            record: Запись логирования
            emoji: Emoji для уровня логирования
            level: Имя уровня логирования
            
        Returns:
            Отформатированное сообщение для Telegram
        """
        # Базовий формат
        message = f"{emoji} <b>[{level}]</b> {record.getMessage()}"
        
        # Добавить информацию об исключении если оно есть
        if record.exc_info and record.exc_info[0] is not None:
            try:
                exc_text = "".join(
                    logging.Formatter().format(record).split("\n")[1:]
                )
                message += f"\n\n<pre>{exc_text}</pre>"
            except Exception:
                # Если не получается форматировать, просто добавить тип исключения
                message += f"\n\n❗ {record.exc_info[0].__name__}"
        
        # Добавить информацию о модуле?
        if level in ["ERROR", "CRITICAL"]:
            message += f"\n📍 {record.name}:{record.lineno}"
        
        # Ограничить длину сообщения (максимум 4096 символов для Telegram)
        if len(message) > 4000:
            message = message[:3950] + "\n...[обрезано]"
        
        return message


def setup_telegram_logging(
    token: str,
    chat_id: int,
    level: str = "WARNING",
) -> logging.Handler:
    """
    Установить Telegram логирование для корневого логгера.
    
    Добавляет TelegramLogHandler к корневому логгеру.
    
    Args:
        token: Telegram Bot API токен
        chat_id: ID чата для логирования
        level: Уровень логирования как строка ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
        
    Returns:
        Созданный TelegramLogHandler
        
    Example:
        >>> handler = setup_telegram_logging("123:ABC", 456789, level="ERROR")
        >>> logging.error("Это сообщение об ошибке отправится в Telegram")
    """
    # Преобразовать строку уровня в число
    log_level = getattr(logging, level.upper(), logging.WARNING)
    
    # Создать обработчик
    handler = TelegramLogHandler(token=token, chat_id=chat_id, level=log_level)
    
    # Добавить форматирование
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    
    # Добавить к корневому логгеру
    logging.getLogger().addHandler(handler)
    
    return handler
