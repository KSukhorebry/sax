from fastapi.testclient import TestClient
import hmac
import hashlib
import os
import json

from main import app


client = TestClient(app)


def test_tilda_webhook_no_secret():
    resp = client.post("/webhook/tilda", json={"order": {"id": 123}})
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    # formatted field indicates if message was successfully formatted


def test_tilda_webhook_with_secret():
    secret = "test-secret"
    os.environ["TILDA_SECRET"] = secret
    body = b'{"order": {"id": 456}}'
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    headers = {"X-Tilda-Signature": signature}
    resp = client.post("/webhook/tilda", data=body, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"


def test_tilda_webhook_with_order_data():
    """Тест webhook с данными заказа для форматирования и отправки."""
    # Убедимся, что TILDA_SECRET не установлена для этого теста
    os.environ.pop("TILDA_SECRET", None)
    
    order_payload = {
        "order": {
            "id": 789,
            "status": "confirmed",
            "created_at": "2026-02-16",
            "total": 5000,
            "customer_name": "John Doe",
            "customer_email": "john@example.com",
            "customer_phone": "+79991234567",
            "items": [
                {"name": "Product A", "quantity": 2, "price": 2000, "total": 4000},
                {"name": "Shipping", "quantity": 1, "price": 1000, "total": 1000},
            ],
            "comment": "Please deliver after 18:00",
        }
    }
    resp = client.post("/webhook/tilda", json=order_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "formatted" in data
    assert "sent" in data
