import pytest
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient
from app.main import app
from app.services.alert_publisher import alert_publisher

@pytest.fixture(autouse=True)
def mock_redis(monkeypatch):
    monkeypatch.setattr(alert_publisher, "publish_alert", AsyncMock())
    monkeypatch.setattr(alert_publisher, "close", AsyncMock())

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
