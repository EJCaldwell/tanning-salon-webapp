from fastapi.testclient import TestClient
import pytest

def test_health_check():
    from src.main import app
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
