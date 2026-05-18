import pytest
from sqlalchemy import inspect
from src.database import engine, Base
from src import models

def test_models_registered_with_base():
    expected_tables = {"clients", "services", "pricing_plans", "credit_balances", "appointments"}
    assert set(Base.metadata.tables.keys()) == expected_tables

def test_tables_created_in_db():
    # Base.metadata.create_all is called in src/main.py
    # We can verify it here
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    expected_tables = {"clients", "services", "pricing_plans", "credit_balances", "appointments"}
    
    for table in expected_tables:
        assert table in existing_tables, f"Table {table} not found in database"

def test_client_model_structure():
    inspector = inspect(engine)
    columns = {col["name"]: col for col in inspector.get_columns("clients")}
    
    assert "id" in columns
    assert "name" in columns
    assert "phone" in columns
    assert "email" in columns
    assert "created_at" in columns
    
    assert models.Client.__table__.c.phone.unique is True
    assert columns["name"]["nullable"] is False

def test_service_model_structure():
    inspector = inspect(engine)
    columns = {col["name"]: col for col in inspector.get_columns("services")}
    
    assert "id" in columns
    assert "name" in columns
    assert "category" in columns
    assert "duration_minutes" in columns
    assert "price_per_session" in columns
