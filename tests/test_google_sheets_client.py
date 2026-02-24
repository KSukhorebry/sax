"""Тесты для клиента Google Sheets."""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from sources.google_sheets_client import GoogleSheetsClient


@patch("sources.google_sheets_client.discovery.build")
@patch("sources.google_sheets_client.Credentials.from_service_account_file")
def test_google_sheets_get_range(mock_creds, mock_build):
    """Test fetching a range from Google Sheets."""
    # Мокируем учетные данные и сервис
    mock_creds.return_value = Mock()
    mock_service = MagicMock()
    mock_build.return_value = mock_service
    
    # Мокируем ответ API
    mock_service.spreadsheets().values().get().execute.return_value = {
        "values": [["Name", "Email"], ["Alice", "alice@example.com"]]
    }
    
    # Устанавливаем путь к учетным данным
    os.environ["GOOGLE_CREDENTIALS_PATH"] = "/tmp/fake_creds.json"
    
    # Мокируем файловую систему
    with patch("os.path.exists", return_value=True):
        with patch("builtins.open", create=True):
            client = GoogleSheetsClient()
            result = client.get_range("fake_id", "Sheet1!A1:B2")
    
    assert result == [["Name", "Email"], ["Alice", "alice@example.com"]]


@patch("sources.google_sheets_client.discovery.build")
@patch("sources.google_sheets_client.Credentials.from_service_account_file")
def test_google_sheets_get_rows_as_dicts(mock_creds, mock_build):
    """Test fetching rows as dictionaries."""
    mock_creds.return_value = Mock()
    mock_service = MagicMock()
    mock_build.return_value = mock_service
    
    # Mock the API response with headers and rows
    mock_service.spreadsheets().values().get().execute.return_value = {
        "values": [
            ["Name", "Email", "Phone"],
            ["Alice", "alice@example.com", "555-1234"],
            ["Bob", "bob@example.com", "555-5678"],
        ]
    }
    
    os.environ["GOOGLE_CREDENTIALS_PATH"] = "/tmp/fake_creds.json"
    
    with patch("os.path.exists", return_value=True):
        with patch("builtins.open", create=True):
            client = GoogleSheetsClient()
            result = client.get_rows_as_dicts("fake_id", "Sheet1!A:C")
    
    assert len(result) == 2
    assert result[0] == {"Name": "Alice", "Email": "alice@example.com", "Phone": "555-1234"}
    assert result[1] == {"Name": "Bob", "Email": "bob@example.com", "Phone": "555-5678"}


def test_google_sheets_get_range_error():
    """Test handling of errors when fetching range."""
    client = GoogleSheetsClient(credentials_path="/nonexistent/path.json")
    result = client.get_range("fake_id", "Sheet1!A1:B2")
    assert result is None
