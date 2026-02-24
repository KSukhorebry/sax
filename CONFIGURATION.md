# Конфигурация saxberd

saxberd использует переменные окружения для конфигурации. Все параметры определены в файле `config.py`.

## Быстрый старт

### 1. Скопируй `.env.example` в `.env`

```bash
cp .env.example .env
```

### 2. Заполни необходимые значения

```bash
# Отредактируй .env с помощью текстового редактора
nano .env
# или
code .env  # VS Code
```

### 3. Проверь конфигурацию

```bash
# Показать статус конфигурации
python config_tool.py status

# Показать все параметры (с скрытыми секретами)
python config_tool.py config

# Валидировать и показать детали
python config_tool.py validate
```

## Категории конфигурации

### 📱 Приложение

```env
ENVIRONMENT=development    # development, production, testing
DEBUG=False                 # Режим отладки
LOG_LEVEL=INFO             # DEBUG, INFO, WARNING, ERROR
```

### 📦 Tilda Webhook

```env
# Секрет для HMAC верификации webhook от Tilda
# Получи в админ-панели Tilda
TILDA_SECRET=your-secret-here
```

### 📊 Google Sheets

```env
# Выбери один из способов:

# Способ 1: Файл service account (для разработки)
GOOGLE_CREDENTIALS_PATH=/path/to/service-account.json

# Способ 2: JSON строка (для Docker/Cloud)
GOOGLE_CREDENTIALS_JSON={"type":"service_account",...}

# ID таблицы (из URL или "Share" → скопируй ID)
GOOGLE_SPREADSHEET_ID=1a2b3c4d5e6f7g8h

# Диапазон ячеек для чтения (Excel A1 notation)
GOOGLE_SHEET_RANGE=Sheet1!A:D
```

**Как получить учетные данные Google:**

1. Перейди в [Google Cloud Console](https://console.cloud.google.com/)
2. Создай новый проект или выбери существующий
3. Включи Google Sheets API
4. Создай сервис-аккаунт (Service Account)
5. Загрузи ключ в формате JSON
6. Дай сервис-аккаунту доступ к таблице (поделись по email)

### 📧 Email (SMTP)

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-specific-password
FROM_EMAIL=noreply@example.com
```

**Для Gmail:**
- Включи двухфакторную аутентификацию
- Создай app-specific password: https://support.google.com/accounts/answer/185833
- Используй этот пароль вместо основного

**Для других SMTP сервисов:**
- Mailgun, SendGrid, AWS SES: используй их SMTP хост и учетные данные
- Локальный MailHog (разработка): `SMTP_HOST=localhost`, `SMTP_PORT=1025`

### 💬 Telegram

```env
# Получи у @BotFather в Telegram: https://t.me/botfather
TELEGRAM_BOT_TOKEN=1234567890:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghij

# ID чата для отправки уведомлений
# Как получить:
# 1. Отправь /start боту
# 2. Используй @userinfobot чтобы получить свой ID
# 3. Или используй веб-версию и посмотри ID в URL
TELEGRAM_CHAT_ID=1234567890

# Уровень логирования для отправки ошибок в Telegram
# Возможные значения: DEBUG, INFO, WARNING, ERROR, CRITICAL
# Рекомендуется: ERROR (отправляет только критические ошибки)
TELEGRAM_LOG_LEVEL=ERROR
```

**Особенности Telegram интеграции:**
- ✅ Отправка уведомлений о заказах через обработчик сообщений
- ✅ Отправка логов ошибок через TelegramLogHandler (асинхронно, не блокирует основной поток)
- ✅ Форматирование с emoji индикаторами уровней (🔍 DEBUG, ℹ️ INFO, ⚠️ WARNING, ❌ ERROR, 🚨 CRITICAL)
- ✅ Автоматическое обрезание длинных сообщений (макс 4096 символов для Telegram)

**Как работает логирование в Telegram:**
1. Все логи уровня `TELEGRAM_LOG_LEVEL` и выше отправляются в Telegram
2. Отправка асинхронна - не влияет на производительность приложения
3. Каждый лог содержит emoji точки (📍) модуля и номер строки для ERROR/CRITICAL
4. Исключения добавляются в лог как форматированный текст

### 🔗 VK (будущая поддержка)

```env
VK_API_TOKEN=vkabcdef1234567890
VK_PEER_ID=1234567890
```

### 📁 Файлы

```env
# Директория с Jinja2 шаблонами
TEMPLATES_DIR=./templates
```

### 🌐 Веб-сервер

```env
HOST=0.0.0.0      # 0.0.0.0 для всех интерфейсов, localhost для локала
PORT=8000         # Порт приложения
WORKERS=1         # Количество рабочих процессов (для production)
```

### 🗄️ БД (будущая поддержка)

```env
DATABASE_URL=postgresql://user:password@localhost:5432/saxberd
```

## Окружения

### Development (разработка)

```bash
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG
SMTP_HOST=localhost
SMTP_PORT=1025  # Используй MailHog для локального SMTP
```

**Запуск:**
```bash
python config_tool.py status
uvicorn main:app --reload
```

### Production (production)

```bash
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=INFO
WORKERS=4
```

**Запуск:**
```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Testing (тестирование)

```bash
ENVIRONMENT=testing
DEBUG=True
LOG_LEVEL=DEBUG
```

**Запуск:**
```bash
pytest tests/ -xvs
```

## Docker

Для использования в Docker сохраняй переменные окружения в `.env`:

```bash
docker compose up --build
```

Docker Compose автоматически загружает переменные из `.env`.

## Проверка конфигурации

Перед запуском проверь конфигурацию:

```bash
python config_tool.py status
```

Результат должен показать какие модули настроены:

```
✓ TILDA WEBHOOK — настроена
✓ EMAIL (SMTP) — настроена
✓ TELEGRAM — настроена
✓ GOOGLE SHEETS — учетные данные и таблица установлены
```

Если видишь `✗`, значит модуль не настроен. Заполни необходимые переменные окружения.

## Примеры конфигурации

### Полная конфигурация (все модули)

```bash
ENVIRONMENT=production
TILDA_SECRET=xyz123
GOOGLE_CREDENTIALS_PATH=/secrets/google.json
GOOGLE_SPREADSHEET_ID=1abc2def3ghi4jkl
SMTP_HOST=smtp.gmail.com
SMTP_USER=noreply@company.com
SMTP_PASSWORD=app_password_here
FROM_EMAIL=noreply@company.com
TELEGRAM_BOT_TOKEN=123456:ABCdef...
TELEGRAM_CHAT_ID=9876543210
HOST=0.0.0.0
PORT=8000
WORKERS=4
```

### Минимальная конфигурация (только Tilda + Email)

```bash
TILDA_SECRET=your-secret
SMTP_HOST=smtp.gmail.com
SMTP_USER=your@gmail.com
SMTP_PASSWORD=app-password
FROM_EMAIL=noreply@example.com
```

### Разработка с MailHog

```bash
ENVIRONMENT=development
DEBUG=True
SMTP_HOST=localhost
SMTP_PORT=1025
FROM_EMAIL=test@localhost
```

Используй MailHog для локального тестирования email:

```bash
docker run -d -p 1025:1025 -p 8025:8025 mailhog/mailhog
# Веб-интерфейс: http://localhost:8025
```

## 📊 Telegram логирование

Самый быстрый способ мониторить ошибки в production - получать логи прямо в Telegram.

### Как включить

1. Убедись что заполнены `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID`
2. (Опционально) Установи уровень логирования в `TELEGRAM_LOG_LEVEL` (по умолчанию `ERROR`)
3. Запусти приложение

```bash
# Логирование включится автоматически если токен установлен
uvicorn main:app --reload

# Или через Docker
docker compose up --build
```

### Уровни логирования

```env
# Отправлять только критические ошибки (рекомендуется для production)
TELEGRAM_LOG_LEVEL=ERROR

# Отправлять предупреждения и ошибки (для разработки)
TELEGRAM_LOG_LEVEL=WARNING

# Отправлять все логи (очень много сообщений!)
TELEGRAM_LOG_LEVEL=DEBUG
```

### Что происходит

Каждый лог отправляется в Telegram с форматированием:
- 🔍 DEBUG - информация для отладки
- ℹ️ INFO - информационные сообщения
- ⚠️ WARNING - предупреждения
- ❌ ERROR - ошибки
- 🚨 CRITICAL - критические ошибки

Пример в Telegram:
```
❌ [ERROR] Ошибка подключения к Google Sheets
📍 sources.google_sheets_client:45
```

### Производительность

- ✅ Отправка асинхронна (не блокирует основное приложение)
- ✅ Не влияет на скорость приложения
- ✅ Долгие обработки идут в фоне

## Управление секретами

### ⚠️ Безопасность

- **Никогда** не коммитай `.env` файл в git
- Используй `.gitignore` (уже содержит `.env`)
- Для production используй переменные окружения, установленные в хостинге
- Скрывай чувствительные данные в логах (автоматически скрывается `config.py`)

### Хранение в production

**Heroku:**
```bash
heroku config:set TILDA_SECRET=xyz123
heroku config:set TELEGRAM_BOT_TOKEN=123456:ABC...
```

**AWS:**
- Используй AWS Secrets Manager или Parameter Store
- Или установи переменные в Lambda environment

**Docker:**
- Используй Docker secrets (для swarm)
- Или передай через environment в docker-compose

**Kubernetes:**
```bash
kubectl create secret generic saxberd-secrets \
  --from-literal=TILDA_SECRET=xyz123 \
  --from-literal=TELEGRAM_BOT_TOKEN=123456:ABC...
```

## Диагностика

### config_tool.py помощь

```bash
python config_tool.py help
```

### Проверить конкретный модуль

```bash
# Проверить конфигурацию в Python
python -c "from config import get_config; print(get_config().validate())"
```

### Логирование

Повысить уровень логирования для диагностики:

```bash
LOG_LEVEL=DEBUG python main.py
```

## Дополнительные ресурсы

- [Google Sheets API Documentation](https://developers.google.com/sheets/api)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [SMTP Configuration](https://en.wikipedia.org/wiki/Simple_Mail_Transfer_Protocol)
- [Jinja2 Templates](https://jinja.palletsprojects.com/)
