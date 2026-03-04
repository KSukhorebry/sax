"""Клиент Google Sheets для чтения данных заказов и контактов."""
import os
import logging
from typing import List, Dict, Any, Optional
from google.oauth2.service_account import Credentials
from googleapiclient import discovery

logger = logging.getLogger(__name__)


class GoogleSheetsClient:
    """Client for reading data from Google Sheets using service account."""

    SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

    def __init__(self, credentials_path: Optional[str] = None):
        """Инициализация клиента Google Sheets.

        Args:
            credentials_path: Путь к файлу service account JSON.
                Если не указан, пытается прочитать из env GOOGLE_CREDENTIALS_PATH
                или используется env GOOGLE_CREDENTIALS_JSON.
        """
        self.credentials_path = (
            credentials_path or os.getenv("GOOGLE_CREDENTIALS_PATH")
        )
        self.credentials = None
        self.service = None
        self._initialized = False

    def _ensure_initialized(self) -> bool:
        """Инициализация credentials и service при первом использовании."""
        if self._initialized:
            return True
        if not self.credentials_path and not os.getenv("GOOGLE_CREDENTIALS_JSON", "service_account.json"):
            logger.warning("Учетные данные Google не настроены")
            return False

        try:
            if self.credentials_path:
                self.credentials = Credentials.from_service_account_file(
                    self.credentials_path, scopes=self.SCOPES
                )
            else:
                import json
            
                cred_json = os.getenv("GOOGLE_CREDENTIALS_JSON", "service_account.json")
                
                if not cred_json:
                    logger.error("GOOGLE_CREDENTIALS_JSON пуст")
                    return False
                
                # Парсим JSON строку в словарь
                try:
                    cred_info = json.loads(cred_json)
                except json.JSONDecodeError as e:
                    logger.error("GOOGLE_CREDENTIALS_JSON содержит некорректный JSON: %s", e)
                    return False
                
                # Используем from_service_account_info вместо from_service_account_file
                self.credentials = Credentials.from_service_account_info(
                    cred_info, scopes=self.SCOPES
                )

            self.service = discovery.build(
                "sheets", "v4", credentials=self.credentials
            )
            logger.info(2)
            self._initialized = True
            return True
        except Exception as e:
            logger.error("Ошибка инициализации клиента Google Sheets: %s", e)
            # return False

    def get_range(
        self, spreadsheet_id: str, range_name: str
    ) -> Optional[List[List[Any]]]:
        """Получить данные из диапазона листа.

        Args:
            spreadsheet_id: ID таблицы.
            range_name: Диапазон в нотации A1 (напр., "Sheet1!A1:D10").

        Returns:
            Список строк (каждая строка — список значений) или None при ошибке.
        """
        if not self._ensure_initialized():
            return None

        try:
            result = (
                self.service.spreadsheets()
                .values()
                .get(spreadsheetId=spreadsheet_id, range=range_name)
                .execute()
            )
            return result.get("values", [])
        except Exception as e:
            logger.error("Ошибка при получении диапазона %s: %s", range_name, e)
            return None

    def get_rows_as_dicts(
        self, spreadsheet_id: str, range_name: str, has_header: bool = True
    ) -> Optional[List[Dict[str, Any]]]:
        """Получить данные и вернуть как список словарей с первой строкой в качестве ключей.

        Args:
            spreadsheet_id: ID таблицы.
            range_name: Диапазон в нотации A1.
            has_header: Если True, первая строка считается заголовком.

        Returns:
            Список словарей или None при ошибке.
        """
        rows = self.get_range(spreadsheet_id, range_name)
        if not rows:
            return None

        if not has_header or len(rows) < 2:
            return None

        headers = rows[0]
        result = []
        for row in rows[1:]:
            # Pad row with empty strings if needed
            padded_row = row + [""] * (len(headers) - len(row))
            result.append(
                {headers[i]: padded_row[i] for i in range(len(headers))}
            )
        return result
