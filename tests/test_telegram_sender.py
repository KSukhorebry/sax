"""Тесты для отправителя Telegram."""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from senders.telegram_sender import TelegramSender


def test_telegram_sender_init():
    """Тест инициализации TelegramSender."""
    sender = TelegramSender(bot_token="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11")
    assert sender.bot_token == "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
    assert sender.bot is not None


def test_telegram_sender_init_from_env(monkeypatch):
    """Test TelegramSender initialization from environment."""
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token123:xyz")
    sender = TelegramSender()
    assert sender.bot_token == "token123:xyz"


def test_telegram_sender_no_token():
    """Test TelegramSender without token."""
    sender = TelegramSender(bot_token=None)
    assert sender.bot is None


@patch("senders.telegram_sender.Bot")
def test_telegram_sender_send_message_sync(mock_bot_class):
    """Test sending message synchronously."""
    mock_bot = MagicMock()
    mock_bot_class.return_value = mock_bot

    # Mock the async send_message
    mock_bot.send_message = AsyncMock()

    sender = TelegramSender(bot_token="test_token")
    result = sender.send_message_sync(
        chat_id="123456",
        text="Test message",
    )

    assert result is True


def test_telegram_sender_send_message_sync_failure():
    """Test sending message failure when bot is not configured."""
    sender = TelegramSender(bot_token=None)
    result = sender.send_message_sync(
        chat_id="123456",
        text="Test message",
    )

    # Should return False when bot is not configured
    assert result is False


@patch("senders.telegram_sender.Bot")
def test_telegram_sender_send_bulk_sync(mock_bot_class):
    """Test sending message to multiple chats."""
    mock_bot = MagicMock()
    mock_bot_class.return_value = mock_bot
    mock_bot.send_message = AsyncMock()

    sender = TelegramSender(bot_token="test_token")
    chat_ids = ["123456", "789012", "345678"]
    count = sender.send_bulk_sync(chat_ids, "Test message")

    assert count == 3
