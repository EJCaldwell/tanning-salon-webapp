import pytest
from pydantic import ValidationError
from datetime import datetime, timezone
from src import schemas, models

def test_client_schema():
    client_data = {"name": "John Doe", "phone": "1234567890", "email": "john@example.com"}
    client_create = schemas.ClientCreate(**client_data)
    assert client_create.name == "John Doe"
    assert client_create.phone == "1234567890"
    assert client_create.email == "john@example.com"

    client_id = "123-456"
    now = datetime.now(timezone.utc)
    client_out = schemas.Client(id=client_id, created_at=now, **client_data)
    assert client_out.id == client_id
    assert client_out.created_at == now

def test_service_schema():
    service_data = {
        "name": "Super Tan",
        "category": models.ServiceCategory.TANNING_UV,
        "duration_minutes": 20,
        "price_per_session": 25.0
    }
    service = schemas.Service(id="srv-1", **service_data)
    assert service.name == "Super Tan"
    assert service.category == models.ServiceCategory.TANNING_UV

def test_pricing_plan_schema():
    plan_data = {
        "service_id": "srv-1",
        "name": "5 Sessions",
        "credits": 5,
        "price": 100.0
    }
    plan = schemas.PricingPlan(id="plan-1", **plan_data)
    assert plan.name == "5 Sessions"
    assert plan.credits == 5

def test_appointment_schema():
    apt_data = {
        "client_id": "cli-1",
        "service_id": "srv-1",
        "start_time": datetime(2023, 1, 1, 10, 0, tzinfo=timezone.utc),
        "end_time": datetime(2023, 1, 1, 10, 30, tzinfo=timezone.utc),
        "status": models.AppointmentStatus.SCHEDULED,
        "is_walk_in": False
    }
    apt = schemas.Appointment(id="apt-1", **apt_data)
    assert apt.status == models.AppointmentStatus.SCHEDULED

def test_orm_mode():
    client_model = models.Client(
        name="Jane Doe",
        phone="0987654321",
        email="jane@example.com"
    )
    # Note: id and created_at will be None until added to session and committed, 
    # but we can set them manually for the test
    client_model.id = "uuid-1"
    client_model.created_at = datetime.now(timezone.utc)
    
    client_schema = schemas.Client.model_validate(client_model)
    assert client_schema.id == client_model.id
    assert client_schema.name == client_model.name
    assert client_schema.phone == client_model.phone
