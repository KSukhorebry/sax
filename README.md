# saxberd — Webhook Order Notification System

Автоматическая обработка заказов из Tilda с уведомлениями по email и Telegram, с поддержкой Google Sheets для доп. данных.

## Архитектура

```
Tilda Webhook
    ↓ (HMAC verify)
/webhook/tilda (main.py)
    ↓
[Parse order]
    ↓
[Fetch Google Sheets] (sources/google_sheets_client.py)
    ↓
[Format message] (formatters/message_formatter.py)
    ↓
[Send Email] (senders/email_sender.py)
[Send Telegram] (senders/telegram_sender.py)
    ↓
Return status
```

## Структура проекта

```
saxberd/
├── main.py                          # FastAPI приложение с webhook endpoint
├── requirements.txt                 # Python зависимости
├── docker-compose.yml               # Docker Compose конфигурация
├── Dockerfile                       # Образ для контейнера
├── templates/
│   └── email_order.txt             # Jinja2 шаблон для email заказа
├── sources/
│   ├── __init__.py
│   └── google_sheets_client.py     # Клиент для Google Sheets API
├── senders/
│   ├── __init__.py
│   ├── email_sender.py             # Отправка по SMTP
│   └── telegram_sender.py          # Отправка в Telegram Bot API
├── formatters/
│   ├── __init__.py
│   └── message_formatter.py        # Форматирование Jinja2 templates
└── tests/
    ├── test_google_sheets_client.py
    ├── test_message_formatter.py
    ├── test_email_sender.py
    ├── test_telegram_sender.py
    └── test_tilda_webhook.py
```

## Установка и запуск

### Локально (с virtualenv)

```bash
# 1. Создать и активировать virtualenv
python3 -m venv .venv
source .venv/bin/activate  # или .venv\Scripts\activate на Windows

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Запустить приложение
uvicorn main:app --host 0.0.0.0 --port 8000

# 4. Запустить тесты
pytest tests/ -xvs
```

### Docker Compose

```bash
# Собрать и запустить контейнер
docker compose up --build

# Открыть в браузере
http://localhost:8000
```

## Конфигурация

### Быстрый старт

```bash
# 1. Скопируй шаблон конфигурации
cp .env.example .env

# 2. Заполни необходимые переменные окружения
nano .env

# 3. Проверь статус конфигурации
python config_tool.py status
```

### Детальное описание

Смотри [CONFIGURATION.md](CONFIGURATION.md) для полного руководства по:
- Всем переменным окружения
- Как получить учетные данные для Google Sheets, Telegram, Gmail
- Telegram логированию (мониторинг ошибок в реальном времени)
- Примеры конфигурации для development/production
- Примеры конфигурации для различных окружений
- Хранение секретов и безопасность
- Диагностика проблем конфигурации

### Утилита конфигурации

```bash
# Показать статус всех модулей
python config_tool.py status

# Показать все параметры (с скрытыми секретами)
python config_tool.py config

# Валидировать конфигурацию
python config_tool.py validate

# Показать справку
python config_tool.py help
```

## API Endpoints

### GET `/`
Проверка статуса приложения.

**Response:**
```json
{"message": "saxberd — placeholder app"}
```

### POST `/webhook/tilda`
Получение и обработка заказа из Tilda.

**Headers:**
```
X-Tilda-Signature: <HMAC-SHA256 hash>  # Опционально (если TILDA_SECRET)
Content-Type: application/json
```

**Body (пример):**
```json
{
  "order": {
    "id": 789,
    "status": "confirmed",
    "created_at": "2026-02-16",
    "total": 5000,
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_phone": "+79991234567",
    "items": [
      {"name": "Product A", "quantity": 2, "price": 2000, "total": 4000}
    ],
    "comment": "Please deliver after 18:00"
  }
}
```

**Response:**
```json
{
  "status": "ok",
  "formatted": true,
  "sent": {
    "email": true,
    "telegram": true
  }
}
```

## Модули

### `sources.google_sheets_client.GoogleSheetsClient`
Чтение данных из Google Sheets.

```python
from sources.google_sheets_client import GoogleSheetsClient

client = GoogleSheetsClient()
rows = client.get_rows_as_dicts(
    spreadsheet_id="...",
    range_name="Sheet1!A:D",
    has_header=True
)
```

### `formatters.message_formatter.MessageFormatter`
Форматирование сообщений через Jinja2.

```python
from formatters.message_formatter import MessageFormatter

formatter = MessageFormatter()
result = formatter.format_plain_text(
    template_name="email_order.txt",
    context={"order_id": 123, ...}
)
```

### `senders.email_sender.EmailSender`
Отправка email по SMTP.

```python
from senders.email_sender import EmailSender

sender = EmailSender()
success = sender.send_email(
    to_email="recipient@example.com",
    subject="Заказ #123",
    body="...",
    is_html=False
)
```

### `senders.telegram_sender.TelegramSender`
Отправка сообщений в Telegram.

```python
from senders.telegram_sender import TelegramSender

sender = TelegramSender()
success = sender.send_message_sync(
    chat_id="1234567890",
    text="Заказ #123 подтвержден"
)
```

## Примеры использования

### 1. Тестирование webhook локально

```bash
curl -X POST http://localhost:8000/webhook/tilda \
  -H "Content-Type: application/json" \
  -d '{
    "order": {
      "id": 123,
      "customer_email": "test@example.com",
      "customer_name": "Test User",
      "total": 1000,
      "items": [{"name": "Item", "quantity": 1, "price": 1000}]
    }
  }'
```

### 2. С HMAC подписью

```bash
# Подписать payload
PAYLOAD='{"order":{"id":123}}'
SIGNATURE=$(echo -n "$PAYLOAD" | openssl dgst -sha256 -hmac "secret-key" -hex | cut -d' ' -f2)

curl -X POST http://localhost:8000/webhook/tilda \
  -H "Content-Type: application/json" \
  -H "X-Tilda-Signature: $SIGNATURE" \
  -d "$PAYLOAD"
```

### 3. Настройка Tilda webhook

1. Перейти в админ Tilda
2. Параметры → Вебхуки
3. Добавить webhook:
   - URL: `https://your-domain.com/webhook/tilda`
   - События: заказы
   - Метод: POST

## Тестирование

```bash
# Запустить все тесты
pytest tests/ -xvs

# Запустить с покрытием
pytest tests/ --cov=. --cov-report=html

# Запустить конкретный тест
pytest tests/test_tilda_webhook.py::test_tilda_webhook_no_secret -v
```

## Особенности

- ✅ HMAC-SHA256 верификация Tilda webhook
- ✅ Интеграция с Google Sheets для доп. данных
- ✅ Форматирование сообщений через Jinja2 шаблоны
- ✅ Отправка по email (SMTP)
- ✅ Отправка в Telegram Bot API
- ✅ Docker поддержка (Compose)
- ✅ Полное покрытие unit тестами (24 теста)
- ✅ Логирование всех операций

## Дальнейшие улучшения

- [ ] Поддержка VK API для отправки сообщений
- [ ] Очередь задач (Celery + Redis)
- [ ] Сохранение заказов в БД
- [ ] Web UI для управления
- [ ] SMS отправка (Twilio/AWS SNS)
- [ ] Webhook для других платформ (Shopify, WooCommerce)

## Лицензия

MIT

## Контакты

Для вопросов и предложений создавайте issues в репозитории.
