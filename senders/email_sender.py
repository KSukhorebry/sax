"""Отправка email через SMTP."""
import os
import logging
import smtplib
from typing import Optional, List
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)


class EmailSender:
    """Отправка email через SMTP сервер."""

    def __init__(
        self,
        smtp_host: Optional[str] = None,
        smtp_port: Optional[int] = None,
        smtp_user: Optional[str] = None,
        smtp_password: Optional[str] = None,
        from_email: Optional[str] = None,
    ):
        """Инициализация отправителя email.

        Args:
            smtp_host: Хост SMTP сервера (env: SMTP_HOST, default: localhost)
            smtp_port: Порт SMTP сервера (env: SMTP_PORT, default: 587)
            smtp_user: Имя пользователя SMTP (env: SMTP_USER)
            smtp_password: Пароль SMTP (env: SMTP_PASSWORD)
            from_email: Адрес отправителя (env: FROM_EMAIL)
        """
        self.smtp_host = smtp_host or os.getenv("SMTP_HOST", "localhost")
        self.smtp_port = int(smtp_port or os.getenv("SMTP_PORT", "587"))
        self.smtp_user = smtp_user or os.getenv("SMTP_USER")
        self.smtp_password = smtp_password or os.getenv("SMTP_PASSWORD")
        self.from_email = from_email or os.getenv("FROM_EMAIL", "noreply@example.com")

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        is_html: bool = False,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
    ) -> bool:
        """Отправить email.

        Args:
            to_email: Адрес получателя
            subject: Тема письма
            body: Тело письма
            is_html: Если True, обрабатывать body как HTML
            cc: Список адресов CC
            bcc: Список адресов BCC

        Returns:
            True если успешно отправлено, иначе False.
        """
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email

            if cc:
                msg["Cc"] = ", ".join(cc)

            # Прикрепить тело
            mime_type = "html" if is_html else "plain"
            msg.attach(MIMEText(body, mime_type, _charset="utf-8"))

            # Подготовить получателей
            recipients = [to_email]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            # Отправить через SMTP
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.from_email, recipients, msg.as_string())

            logger.info("Email отправлен %s: %s", to_email, subject)
            return True

        except Exception as e:
            logger.error("Ошибка при отправке email %s: %s", to_email, e)
            return False

    def send_bulk(self, recipients: List[dict], subject: str, body: str) -> int:
        """Отправить email нескольким получателям.

        Args:
            recipients: Список дикт с 'email', опционально 'name'
            subject: Тема письма
            body: Тело письма

        Returns:
            Количество успешно отправленных писем.
        """
        count = 0
        for recipient in recipients:
            email = recipient.get("email")
            if email:
                if self.send_email(email, subject, body):
                    count += 1
        return count
