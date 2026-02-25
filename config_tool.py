#!/usr/bin/env python3
"""Утилита для управления конфигурацией saxberd."""
import json
import sys
from config import get_config, Config, DevelopmentConfig, ProductionConfig, TestingConfig


def print_config_status():
    """Вывести статус конфигурации приложения."""
    config = get_config()
    status = config.validate()
    
    print("=" * 60)
    print("SAXBERD CONFIGURATION STATUS")
    print("=" * 60)
    print()
    
    # Приложение
    print("📱 ПРИЛОЖЕНИЕ")
    app_status = status["app"]
    print(f"  Версия: {app_status['version']}")
    print(f"  Отладка: {'✓ ВКЛ' if app_status['debug'] else '✗ ВЫКЛ'}")
    print(f"  Уровень логирования: {app_status['log_level']}")
    print()
    
    # Tilda
    print("📦 TILDA WEBHOOK")
    print(f"  {'✓ Настроена' if status['tilda']['configured'] else '✗ Не настроена'}")
    print()
    
    # Google Sheets
    print("📊 GOOGLE SHEETS")
    gs_status = status["google_sheets"]
    print(f"  {'✓ Учетные данные' if gs_status['configured'] else '✗ Учетные данные отсутствуют'}")
    print(f"  Таблица: {'✓ Установлена' if gs_status['spreadsheet_id'] else '✗ Не установлена'}")
    print(f"  Диапазон: {gs_status['range']}")
    print()
    
    # Email
    print("📧 EMAIL (SMTP)")
    email_status = status["email"]
    print(f"  {'✓ Настроена' if email_status['configured'] else '✗ Не настроена'}")
    if email_status["configured"]:
        print(f"  Хост: {email_status['host']}")
        print(f"  Порт: {email_status['port']}")
        print(f"  От: {email_status['from']}")
    print()
    
    # Telegram
    print("💬 TELEGRAM")
    print(f"  {'✓ Настроена' if status['telegram']['configured'] else '✗ Не настроена'}")
    print()
    
    # VK
    print("🔗 VK")
    print(f"  {'✓ Настроена' if status['vk']['configured'] else '✗ Не настроена'}")
    print()
    
    # Файлы
    print("📁 ФАЙЛЫ")
    print(f"  Шаблоны: {status['templates_dir']}")
    print()
    
    # Веб-сервер
    print("🌐 ВЕБ-СЕРВЕР")
    web_status = status["web"]
    print(f"  Адрес: {web_status['host']}:{web_status['port']}")
    print(f"  Рабочих процессов: {web_status['workers']}")
    print()
    
    print("=" * 60)


def print_config_dict():
    """Вывести всю конфигурацию как JSON (с скрытыми секретами)."""
    config = get_config()
    config_dict = config.to_dict()
    
    print(json.dumps(config_dict, indent=2, ensure_ascii=False))


def print_help():
    """Вывести справку."""
    print("""
saxberd Configuration Tool

Использование:
  python config_tool.py [команда]

Команды:
  status       Показать статус конфигурации (по умолчанию)
  config       Показать все параметры конфигурации в JSON
  validate     Проверить конфигурацию и вывести результат
  help         Показать эту справку

Примеры:
  python config_tool.py status
  python config_tool.py config
  ENVIRONMENT=production python config_tool.py status
    """)


def main():
    """Главная функция."""
    command = sys.argv[1] if len(sys.argv) > 1 else "status"
    
    if command == "help":
        print_help()
    elif command == "config":
        print_config_dict()
    elif command == "validate":
        config = get_config()
        status = config.validate()
        print(json.dumps(status, indent=2, ensure_ascii=False))
    else:
        print_config_status()


if __name__ == "__main__":
    main()
