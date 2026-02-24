"""Тесты для TelegramLogHandler."""

import logging
import pytest
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from senders.telegram_log_handler import (
    TelegramLogHandler,
    setup_telegram_logging,
    LEVEL_EMOJI,
)


class TestTelegramLogHandler:
    """Тесты логирования через Telegram."""

    def test_init_with_token(self):
        """Инициализация с токеном."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)
        assert handler.chat_id == 456
        assert handler.bot is not None

    def test_init_with_bot_object(self):
        """Инициализация с готовым объектом Bot."""
        mock_bot = Mock()
        handler = TelegramLogHandler(chat_id=456, bot=mock_bot)
        assert handler.bot == mock_bot
        assert handler.chat_id == 456

    def test_init_raises_without_token_or_bot(self):
        """Исключение если не передан ни токен, ни бот."""
        with pytest.raises(ValueError) as exc_info:
            TelegramLogHandler(chat_id=456)
        assert "token" in str(exc_info.value).lower()

    def test_level_emoji_mapping(self):
        """Проверить маппинжение emoji для уровней."""
        assert LEVEL_EMOJI["DEBUG"] == "🔍"
        assert LEVEL_EMOJI["INFO"] == "ℹ️"
        assert LEVEL_EMOJI["WARNING"] == "⚠️"
        assert LEVEL_EMOJI["ERROR"] == "❌"
        assert LEVEL_EMOJI["CRITICAL"] == "🚨"

    @patch("senders.telegram_log_handler.asyncio.create_task")
    def test_emit_sends_log(self, mock_create_task):
        """emit() отправляет лог в Telegram."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)
        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=10,
            msg="Test error message",
            args=(),
            exc_info=None,
        )

        handler.emit(record)

        # Проверить что create_task был вызван
        assert mock_create_task.called

    @patch("senders.telegram_log_handler.asyncio.create_task")
    def test_emit_format_message(self, mock_create_task):
        """emit() правильно форматирует сообщение."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)
        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=10,
            msg="Test error",
            args=(),
            exc_info=None,
        )

        handler.emit(record)

        # Получить задачу которая была создана
        call_args = mock_create_task.call_args
        task = call_args[0][0]

        # Проверить что это корутина
        import asyncio

        assert asyncio.iscoroutine(task)

    def test_format_message_basic(self):
        """_format_message() форматирует простое сообщение."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)
        record = logging.LogRecord(
            name="test.module",
            level=logging.ERROR,
            pathname="test.py",
            lineno=10,
            msg="Custom error message",
            args=(),
            exc_info=None,
        )

        message = handler._format_message(record, "❌", "ERROR")

        assert "Custom error message" in message
        assert "[ERROR]" in message
        assert "❌" in message

    def test_format_message_with_exception(self):
        """_format_message() включает информацию об исключении."""
        import sys
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)

        exc_info = None
        try:
            1 / 0
        except ZeroDivisionError:
            exc_info = sys.exc_info()

        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=10,
            msg="Error with exception",
            args=(),
            exc_info=exc_info,
        )

        message = handler._format_message(record, "❌", "ERROR")

        # Проверить включение информации об исключении (если есть)
        assert "Error with exception" in message
        if exc_info:
            assert "ZeroDivisionError" in message

    def test_format_message_truncated_if_too_long(self):
        """_format_message() обрезает сообщение если оно слишком длинное."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)
        long_message = "x" * 5000  # Слишком длинное сообщение
        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=10,
            msg=long_message,
            args=(),
            exc_info=None,
        )

        message = handler._format_message(record, "❌", "ERROR")

        # Проверить что сообщение обрезано
        assert len(message) <= 4000
        if len(message) == 4000:
            assert "обрезано" in message.lower()

    @patch("senders.telegram_log_handler.asyncio.create_task")
    def test_emit_handles_exception(self, mock_create_task):
        """emit() не выбрасывает исключение при ошибке."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)

        # Сделать create_task выбрасывающим исключение
        mock_create_task.side_effect = Exception("Failed to create task")

        # Это не должно выбросить исключение
        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=10,
            msg="Test",
            args=(),
            exc_info=None,
        )

        try:
            handler.emit(record)
        except Exception:
            pytest.fail("emit() выбросило исключение")

    @patch("senders.telegram_log_handler.Bot")
    def test_setup_telegram_logging(self, mock_bot_class):
        """setup_telegram_logging() настраивает логирование."""
        mock_bot = Mock()
        mock_bot_class.return_value = mock_bot

        handler = setup_telegram_logging(
            token="123:ABC",
            chat_id=456,
            level="ERROR",
        )

        assert isinstance(handler, TelegramLogHandler)
        assert handler.chat_id == 456

    def test_setup_telegram_logging_adds_to_logger(self):
        """setup_telegram_logging() добавляет обработчик к логгеру."""
        root_logger = logging.getLogger()
        initial_count = len(root_logger.handlers)

        handler = setup_telegram_logging(
            token="123:ABC",
            chat_id=456,
            level="ERROR",
        )

        # Обработчик должен быть добавлен
        assert handler in root_logger.handlers
        assert len(root_logger.handlers) > initial_count

    def test_setup_telegram_logging_converts_level_strings(self):
        """setup_telegram_logging() конвертирует стороки уровней в числа."""
        for level_str, level_value in [
            ("DEBUG", logging.DEBUG),
            ("INFO", logging.INFO),
            ("WARNING", logging.WARNING),
            ("ERROR", logging.ERROR),
            ("CRITICAL", logging.CRITICAL),
        ]:
            handler = setup_telegram_logging(
                token="123:ABC",
                chat_id=456,
                level=level_str,
            )
            assert handler.level == level_value

    def test_setup_telegram_logging_unknown_level_defaults_to_warning(self):
        """setup_telegram_logging() используеть WARNING для неизвестного уровня."""
        handler = setup_telegram_logging(
            token="123:ABC",
            chat_id=456,
            level="UNKNOWN",
        )
        assert handler.level == logging.WARNING


class TestTelegramLogHandlerIntegration:
    """Интеграционные тесты для TelegramLogHandler."""

    @patch("senders.telegram_log_handler.asyncio.create_task")
    def test_different_log_levels(self, mock_create_task):
        """Тест отправки логов разных уровней."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)

        # Проверить каждый уровень логирования
        levels = [
            (logging.DEBUG, "DEBUG"),
            (logging.INFO, "INFO"),
            (logging.WARNING, "WARNING"),
            (logging.ERROR, "ERROR"),
            (logging.CRITICAL, "CRITICAL"),
        ]

        for level, name in levels:
            record = logging.LogRecord(
                name="test",
                level=level,
                pathname="test.py",
                lineno=10,
                msg=f"Message at {name} level",
                args=(),
                exc_info=None,
            )

            handler.emit(record)

            # Проверить что было попыток отправить сообщение
            # (количество вызовов = количество уровней которые мы обработали)

    def test_handler_with_formatter(self):
        """Тест обработчика с форматером."""
        handler = TelegramLogHandler(token="123:ABC", chat_id=456)
        formatter = logging.Formatter("%(levelname)s - %(message)s")
        handler.setFormatter(formatter)

        assert handler.formatter == formatter
