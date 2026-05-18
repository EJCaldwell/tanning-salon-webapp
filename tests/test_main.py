from fastapi.testclient import TestClient
import pytest
from src import models

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_client_endpoint(client):
    response = client.post(
        "/clients/",
        json={"name": "John Doe", "phone": "1234567890", "email": "john@example.com"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["phone"] == "1234567890"
    assert "id" in data

def test_create_client_duplicate_phone_returns_existing_client(client):
    first_response = client.post(
        "/clients/",
        json={"name": "John Doe", "phone": "1234567890"}
    )
    response = client.post(
        "/clients/",
        json={"name": "Jane Doe", "phone": "1234567890"}
    )
    assert response.status_code == 200
    assert response.json()["id"] == first_response.json()["id"]
    assert response.json()["name"] == "John Doe"

def test_get_services_endpoint(client, db_session):
    # Manually add a service via CRUD or direct DB for testing GET
    from src import crud, schemas
    crud.create_service(db=db_session, service=schemas.ServiceCreate(
        name="UV Tanning",
        category=models.ServiceCategory.TANNING_UV,
        duration_minutes=20,
        price_per_session=15.0
    ))
    
    response = client.get("/services/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "UV Tanning"
