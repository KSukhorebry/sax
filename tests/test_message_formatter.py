"""Тесты для форматера сообщений."""
import os
import pytest
import tempfile
from pathlib import Path
from formatters.message_formatter import MessageFormatter


@pytest.fixture
def temp_templates_dir():
    """Create temporary templates directory with sample templates."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create email template
        email_template = Path(tmpdir) / "test_email.txt"
        email_template.write_text(
            "Subject: Hello {{ name }}\n\n"
            "Hello {{ name }},\n\n"
            "Your order #{{ order_id }} is {{ status }}."
        )

        # Create SMS template
        sms_template = Path(tmpdir) / "test_sms.txt"
        sms_template.write_text("Order #{{ order_id }}: {{ status }}")

        yield tmpdir


def test_formatter_format_plain_text(temp_templates_dir):
    """Тест форматирования простого текста из шаблона."""
    formatter = MessageFormatter(templates_dir=temp_templates_dir)
    context = {"name": "Alice", "order_id": 123, "status": "confirmed"}
    result = formatter.format_plain_text("test_email.txt", context)

    assert result is not None
    assert "Alice" in result
    assert "123" in result
    assert "confirmed" in result


def test_formatter_format_email(temp_templates_dir):
    """Test email formatting returns subject and body."""
    formatter = MessageFormatter(templates_dir=temp_templates_dir)
    context = {
        "name": "Bob",
        "order_id": 456,
        "status": "shipped",
        "subject": "Order Update",
    }
    result = formatter.format_email("test_email.txt", context)

    assert result is not None
    assert "subject" in result
    assert "body" in result
    assert result["subject"] == "Order Update"
    assert "Bob" in result["body"]


def test_formatter_format_sms(temp_templates_dir):
    """Test SMS formatting."""
    formatter = MessageFormatter(templates_dir=temp_templates_dir)
    context = {"order_id": 789, "status": "delivered"}
    result = formatter.format_sms("test_sms.txt", context)

    assert result is not None
    assert "789" in result
    assert "delivered" in result


def test_formatter_missing_template(temp_templates_dir):
    """Тест обработки отсутствующего шаблона."""
    formatter = MessageFormatter(templates_dir=temp_templates_dir)
    result = formatter.format_plain_text("nonexistent.txt", {})
    assert result is None


def test_formatter_format_json():
    """Тест форматирования JSON."""
    formatter = MessageFormatter(templates_dir=tempfile.gettempdir())
    data = {"order_id": 100, "items": [{"name": "Item1", "qty": 2}]}
    result = formatter.format_json(data, pretty=True)

    assert result is not None
    assert "order_id" in result
    assert "100" in result
    assert "Item1" in result


def test_formatter_create_templates_dir():
    """Test that formatter creates templates dir if not exists."""
    with tempfile.TemporaryDirectory() as tmpdir:
        nonexistent = os.path.join(tmpdir, "new_templates")
        assert not os.path.exists(nonexistent)

        formatter = MessageFormatter(templates_dir=nonexistent)

        assert os.path.exists(nonexistent)
