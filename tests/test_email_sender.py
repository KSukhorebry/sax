"""Тесты для отправителя email."""
import pytest
from unittest.mock import patch, MagicMock
from senders.email_sender import EmailSender


def test_email_sender_init():
    """Тест инициализации EmailSender."""
    sender = EmailSender(
        smtp_host="smtp.example.com",
        smtp_port=587,
        smtp_user="user@example.com",
        smtp_password="password",
        from_email="noreply@example.com",
    )
    assert sender.smtp_host == "smtp.example.com"
    assert sender.smtp_port == 587
    assert sender.from_email == "noreply@example.com"


def test_email_sender_init_from_env(monkeypatch):
    """Test EmailSender initialization from environment variables."""
    monkeypatch.setenv("SMTP_HOST", "mail.example.com")
    monkeypatch.setenv("SMTP_PORT", "25")
    monkeypatch.setenv("FROM_EMAIL", "alerts@example.com")

    sender = EmailSender()
    assert sender.smtp_host == "mail.example.com"
    assert sender.smtp_port == 25
    assert sender.from_email == "alerts@example.com"


@patch("senders.email_sender.smtplib.SMTP")
def test_email_sender_send_email(mock_smtp):
    """Test sending an email."""
    mock_server = MagicMock()
    mock_smtp.return_value.__enter__.return_value = mock_server

    sender = EmailSender()
    result = sender.send_email(
        to_email="recipient@example.com",
        subject="Test Subject",
        body="Test Body",
    )

    assert result is True
    mock_server.starttls.assert_called_once()
    mock_server.sendmail.assert_called_once()


@patch("senders.email_sender.smtplib.SMTP")
def test_email_sender_send_email_with_auth(mock_smtp):
    """Test sending email with authentication."""
    mock_server = MagicMock()
    mock_smtp.return_value.__enter__.return_value = mock_server

    sender = EmailSender(
        smtp_user="user@example.com",
        smtp_password="password",
    )
    result = sender.send_email(
        to_email="recipient@example.com",
        subject="Test Subject",
        body="Test Body",
    )

    assert result is True
    mock_server.login.assert_called_once_with("user@example.com", "password")


@patch("senders.email_sender.smtplib.SMTP")
def test_email_sender_send_email_failure(mock_smtp):
    """Test email sending failure."""
    mock_smtp.side_effect = Exception("SMTP Connection Failed")

    sender = EmailSender()
    result = sender.send_email(
        to_email="recipient@example.com",
        subject="Test Subject",
        body="Test Body",
    )

    assert result is False


@patch("senders.email_sender.smtplib.SMTP")
def test_email_sender_send_bulk(mock_smtp):
    """Test sending email to multiple recipients."""
    mock_server = MagicMock()
    mock_smtp.return_value.__enter__.return_value = mock_server

    sender = EmailSender()
    recipients = [
        {"email": "user1@example.com", "name": "User 1"},
        {"email": "user2@example.com", "name": "User 2"},
    ]
    count = sender.send_bulk(recipients, "Subject", "Body")

    assert count == 2
    assert mock_server.sendmail.call_count == 2
