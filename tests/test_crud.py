import pytest
from sqlalchemy.orm import Session
from src import crud, schemas, models

def test_create_client(db_session: Session):
    client_in = schemas.ClientCreate(name="John Doe", phone="1234567890", email="john@example.com")
    db_client = crud.create_client(db=db_session, client=client_in)
    assert db_client.name == "John Doe"
    assert db_client.phone == "1234567890"
    assert db_client.id is not None

def test_get_client_by_phone(db_session: Session):
    client_in = schemas.ClientCreate(name="Jane Doe", phone="0987654321")
    crud.create_client(db=db_session, client=client_in)
    db_client = crud.get_client_by_phone(db=db_session, phone="0987654321")
    assert db_client is not None
    assert db_client.name == "Jane Doe"

def test_create_service(db_session: Session):
    service_in = schemas.ServiceCreate(
        name="UV Tanning",
        category=models.ServiceCategory.TANNING_UV,
        duration_minutes=20,
        price_per_session=15.0
    )
    db_service = crud.create_service(db=db_session, service=service_in)
    assert db_service.name == "UV Tanning"
    assert db_service.id is not None

def test_get_services(db_session: Session):
    service_in1 = schemas.ServiceCreate(
        name="UV Tanning",
        category=models.ServiceCategory.TANNING_UV,
        duration_minutes=20,
        price_per_session=15.0
    )
    service_in2 = schemas.ServiceCreate(
        name="Spray Tan",
        category=models.ServiceCategory.TANNING_SPRAY,
        duration_minutes=15,
        price_per_session=25.0
    )
    crud.create_service(db=db_session, service=service_in1)
    crud.create_service(db=db_session, service=service_in2)
    services = crud.get_services(db=db_session)
    assert len(services) == 2
