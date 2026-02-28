from fastapi import FastAPI, Request, Header, HTTPException
import os
import hmac
import hashlib
import logging
from config import get_config
from codecs import decode
from sources.google_sheets_client import GoogleSheetsClient
from formatters.message_formatter import MessageFormatter
from senders.email_sender import EmailSender
from senders.telegram_sender import TelegramSender
from senders.telegram_log_handler import setup_telegram_logging

# Инициализация конфигурации
config = get_config()

logger = logging.getLogger("saxberd")
logging.basicConfig(level=config.LOG_LEVEL)

# Установить Telegram логирование если токен настроен
if config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID:
    try:
        setup_telegram_logging(
            token=config.TELEGRAM_BOT_TOKEN,
            chat_id=int(config.TELEGRAM_CHAT_ID),
            level=config.TELEGRAM_LOG_LEVEL,
        )
        logger.info("✅ Telegram логирование включено")
    except Exception as exc:
        logger.warning(f"⚠️ Не удалось включить Telegram логирование: {exc}")

app = FastAPI()
gs_client = GoogleSheetsClient()
formatter = MessageFormatter()
email_sender = EmailSender()
telegram_sender = TelegramSender()


@app.get("/")
def read_root():
    return {"message": "saxberd — placeholder app"}


@app.post("/webhook/tilda")
async def tilda_webhook(request: Request, x_tilda_signature: str = Header(None)):
    logger.info("start")
    """Получить callback вебхук от Tilda.

    Если установлена `TILDA_SECRET` в переменных окружения, проверяет
    HMAC-SHA256 подпись для сырого тела запроса. Имя заголовка для подписи —
    `X-Tilda-Signature` (регистр не важен) — принимается через параметр
    `x_tilda_signature`.

    Endpoint принимает JSON или form-encoded payload и возвращает 200
    при успехе.
    """
    body = await request.body()
    logger.info(logger.info(body.decode("utf-8")))

    # Проверка HMAC подписи если секрет настроен
    if config.TILDA_SECRET:
        if not x_tilda_signature:
            logger.warning("Секрет Tilda настроен, но заголовок подписи не предоставлен")
            raise HTTPException(status_code=401, detail="Отсутствует подпись")

        computed = hmac.new(config.TILDA_SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(computed, x_tilda_signature):
            logger.warning("Некорректная подпись Tilda")
            raise HTTPException(status_code=401, detail="Некорректная подпись")

    # Попытка парса JSON, иначе form-данные
    payload = None
    try:
        payload = await request.json()
    except Exception:
        try:
            form = await request.form()
            payload = dict(form)
        except Exception:
            payload = {"raw": body.decode(errors="replace")}

    # Базовая обработка: извлечение информации о заказе, если присутствует
    order_info = {}
    if isinstance(payload, dict):
        # Ключи могут варьироваться — оставляем универсальной
        order_info["payload_keys"] = list(payload.keys())
        if "order" in payload:
            order_info["order"] = payload.get("order")
        if "payment" in payload:
            order_info["payment"] = payload.get("payment")

    logger.info("Получен вебхук Tilda: %s", order_info)

    # Получить дополнительные данные из Google Sheets если настроено
    sheet_data = None
    if config.GOOGLE_SPREADSHEET_ID:
        sheet_data = gs_client.get_rows_as_dicts(
            config.GOOGLE_SPREADSHEET_ID,
            config.GOOGLE_SHEET_RANGE
        )
        if sheet_data:
            logger.info("Получено %d строк из Google Sheets", len(sheet_data))
            order_info["sheet_data"] = sheet_data
        else:
            logger.warning("Не удалось получить данные из Google Sheets")
    else:
        logger.debug("Google Sheets не настроена (GOOGLE_SPREADSHEET_ID не установлена)")

    # Форматирование сообщения из payload Tilda (пример: email заказа)
    formatted_message = None
    subject = None
    if "order" in payload and isinstance(payload["order"], dict):
        order = payload["order"]
        context = {
            "order_id": order.get("id", "N/A"),
            "status": order.get("status", "ожидание"),
            "date": order.get("created_at", ""),
            "total": order.get("total", 0),
            "customer_name": order.get("customer_name", ""),
            "customer_email": order.get("customer_email", ""),
            "customer_phone": order.get("customer_phone", ""),
            "items": order.get("items", []),
            "comment": order.get("comment", ""),
            "subject": f"Заказ #{order.get('id', 'N/A')}",
        }
        subject = context["subject"]
        # Создание форматированного сообщения с помощью шаблона
        try:
            formatted_message = formatter.format_plain_text("email_order.txt", context)
            logger.info("Сообщение отформатировано: %d символов", len(formatted_message or ""))
        except Exception as e:
            logger.error("Не удалось отформатировать сообщение: %s", e)

    # Отправка форматированного сообщения по email и Telegram
    send_status = {"email": False, "telegram": False}
    if formatted_message and subject:
        # Отправить по email если доступен email клиента
        customer_email = (
            payload.get("order", {}).get("customer_email") 
            if isinstance(payload.get("order"), dict) else None
        )
        if customer_email:
            if email_sender.send_email(customer_email, subject, formatted_message):
                send_status["email"] = True
                logger.info("Уведомление о заказе отправлено на email: %s", customer_email)
            else:
                logger.warning("Не удалось отправить email на %s", customer_email)

        # Отправить в Telegram если настроен ID чата
        if config.TELEGRAM_CHAT_ID:
            if telegram_sender.send_message_sync(config.TELEGRAM_CHAT_ID, formatted_message):
                send_status["telegram"] = True
                logger.info("Уведомление о заказе отправлено в Telegram: %s", config.TELEGRAM_CHAT_ID)
            else:
                logger.warning("Не удалось отправить сообщение в Telegram")

    return {"status": "ok", "formatted": formatted_message is not None, "sent": send_status}
