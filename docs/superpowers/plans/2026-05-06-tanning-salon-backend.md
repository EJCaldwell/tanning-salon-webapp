# Tanning Salon Backend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a FastAPI backend with SQLite to manage a tanning salon's clients, appointments, and credit-based pricing plans.

**Architecture:** A standard monolith using FastAPI, SQLAlchemy (ORM), and Pydantic (validation). Business logic for credit deduction and availability checks will be centralized in a CRUD layer.

**Tech Stack:** Python 3.10+, FastAPI, SQLAlchemy, SQLite, Pydantic, pytest.

---

### Task 1: Project Setup & Database Configuration

**Files:**
- Create: `requirements.txt`
- Create: `src/database.py`
- Create: `src/__init__.py`
- Create: `src/main.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Create requirements.txt**
```text
fastapi
sqlalchemy
pydantic
uvicorn
pytest
httpx
```

- [ ] **Step 2: Create database connection in `src/database.py`**
```python
from sqlalchemy import create_all, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./tanning_salon.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 3: Create base FastAPI app in `src/main.py`**
```python
from fastapi import FastAPI

app = FastAPI(title="Tanning Salon API")

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

- [ ] **Step 4: Verify setup with a test**
Create `tests/test_main.py`:
```python
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```
Run: `pytest tests/test_main.py`
Expected: PASS

- [ ] **Step 5: Commit**
```bash
git add requirements.txt src/ tests/
git commit -m "chore: initial project setup and database config"
```

---

### Task 2: Data Models (SQLAlchemy)

**Files:**
- Create: `src/models.py`

- [ ] **Step 1: Define SQLAlchemy models**
```python
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .database import Base
import enum

class ServiceCategory(enum.Enum):
    TANNING_UV = "TANNING_UV"
    TANNING_SPRAY = "TANNING_SPRAY"
    TEETH_WHITENING = "TEETH_WHITENING"

class AppointmentStatus(enum.Enum):
    SCHEDULED = "SCHEDULED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"

def generate_uuid():
    return str(uuid.uuid4())

class Client(Base):
    __tablename__ = "clients"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Service(Base):
    __tablename__ = "services"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False)
    category = Column(Enum(ServiceCategory), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    price_per_session = Column(Float, nullable=False)

class PricingPlan(Base):
    __tablename__ = "pricing_plans"
    id = Column(String, primary_key=True, default=generate_uuid)
    service_id = Column(String, ForeignKey("services.id"))
    name = Column(String, nullable=False)
    credits = Column(Integer, nullable=False) # -1 for unlimited
    price = Column(Float, nullable=False)

class CreditBalance(Base):
    __tablename__ = "credit_balances"
    id = Column(String, primary_key=True, default=generate_uuid)
    client_id = Column(String, ForeignKey("clients.id"))
    service_id = Column(String, ForeignKey("services.id"))
    balance = Column(Integer, default=0)
    is_monthly = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=True)

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(String, primary_key=True, default=generate_uuid)
    client_id = Column(String, ForeignKey("clients.id"))
    service_id = Column(String, ForeignKey("services.id"))
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    status = Column(Enum(AppointmentStatus), default=AppointmentStatus.SCHEDULED)
    is_walk_in = Column(Boolean, default=False)
```

- [ ] **Step 2: Initialize database tables**
Update `src/main.py`:
```python
from .database import engine, Base
Base.metadata.create_all(bind=engine)
```

- [ ] **Step 3: Commit**
```bash
git add src/models.py src/main.py
git commit -m "feat: define database models"
```

---

### Task 3: Pydantic Schemas

**Files:**
- Create: `src/schemas.py`

- [ ] **Step 1: Define Schemas**
```python
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from .models import ServiceCategory, AppointmentStatus

class ClientBase(BaseModel):
    name: str
    phone: str
    email: Optional[EmailStr] = None

class ClientCreate(ClientBase):
    pass

class Client(ClientBase):
    id: str
    created_at: datetime
    class Config:
        orm_mode = True

class ServiceBase(BaseModel):
    name: str
    category: ServiceCategory
    duration_minutes: int
    price_per_session: float

class Service(ServiceBase):
    id: str
    class Config:
        orm_mode = True

class PricingPlanBase(BaseModel):
    name: str
    credits: int
    price: float

class PricingPlan(PricingPlanBase):
    id: str
    service_id: str
    class Config:
        orm_mode = True

class AppointmentBase(BaseModel):
    service_id: str
    start_time: datetime
    is_walk_in: bool = False

class AppointmentCreate(AppointmentBase):
    client_name: str
    client_phone: str

class Appointment(AppointmentBase):
    id: str
    client_id: str
    end_time: datetime
    status: AppointmentStatus
    class Config:
        orm_mode = True
```

- [ ] **Step 2: Commit**
```bash
git add src/schemas.py
git commit -m "feat: add pydantic schemas"
```

---

### Task 4: Client & Service CRUD

**Files:**
- Create: `src/crud.py`
- Modify: `src/main.py`

- [ ] **Step 1: Implement Client and Service CRUD**
In `src/crud.py`:
```python
from sqlalchemy.orm import Session
from . import models, schemas

def get_client_by_phone(db: Session, phone: str):
    return db.query(models.Client).filter(models.Client.phone == phone).first()

def create_client(db: Session, client: schemas.ClientCreate):
    db_client = models.Client(**client.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

def get_services(db: Session):
    return db.query(models.Service).all()

def create_service(db: Session, service: schemas.ServiceBase):
    db_service = models.Service(**service.dict())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service
```

- [ ] **Step 2: Add Endpoints to `src/main.py`**
```python
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from . import crud, models, schemas, database

@app.post("/clients/", response_model=schemas.Client)
def create_client(client: schemas.ClientCreate, db: Session = Depends(database.get_db)):
    db_client = crud.get_client_by_phone(db, phone=client.phone)
    if db_client:
        return db_client
    return crud.create_client(db=db, client=client)

@app.get("/services/", response_model=List[schemas.Service])
def read_services(db: Session = Depends(database.get_db)):
    return crud.get_services(db)
```

- [ ] **Step 3: Commit**
```bash
git add src/crud.py src/main.py
git commit -m "feat: client and service crud with endpoints"
```

---

### Task 5: Credits & Plan Purchases

**Files:**
- Modify: `src/crud.py`
- Modify: `src/main.py`

- [ ] **Step 1: Implement Plan Purchase logic**
In `src/crud.py`:
```python
from datetime import datetime, timedelta

def get_plan(db: Session, plan_id: str):
    return db.query(models.PricingPlan).filter(models.PricingPlan.id == plan_id).first()

def purchase_plan(db: Session, client_id: str, plan_id: str):
    plan = get_plan(db, plan_id)
    if not plan:
        return None
    
    balance = db.query(models.CreditBalance).filter(
        models.CreditBalance.client_id == client_id,
        models.CreditBalance.service_id == plan.service_id
    ).first()

    expires_at = None
    is_monthly = False
    if "Monthly" in plan.name: # Simple naming convention check
        is_monthly = True
        expires_at = datetime.utcnow() + timedelta(days=30)

    if balance:
        if is_monthly:
            balance.balance = -1
            balance.is_monthly = True
            balance.expires_at = expires_at
        else:
            balance.balance += plan.credits
    else:
        balance = models.CreditBalance(
            client_id=client_id,
            service_id=plan.service_id,
            balance=plan.credits,
            is_monthly=is_monthly,
            expires_at=expires_at
        )
        db.add(balance)
    
    db.commit()
    db.refresh(balance)
    return balance
```

- [ ] **Step 2: Add purchase endpoint to `src/main.py`**
```python
@app.post("/clients/{client_id}/purchase/{plan_id}")
def purchase_plan(client_id: str, plan_id: str, db: Session = Depends(database.get_db)):
    balance = crud.purchase_plan(db, client_id=client_id, plan_id=plan_id)
    if not balance:
        raise HTTPException(status_code=404, detail="Plan or Client not found")
    return {"status": "success", "balance": balance.balance}
```

- [ ] **Step 3: Commit**
```bash
git add src/crud.py src/main.py
git commit -m "feat: credit purchase logic"
```

---

### Task 6: Appointment Booking & Auto-Deduction

**Files:**
- Modify: `src/crud.py`
- Modify: `src/main.py`

- [ ] **Step 1: Implement Booking Logic with Availability and Auto-Deduction**
In `src/crud.py`:
```python
def create_appointment(db: Session, appointment: schemas.AppointmentCreate):
    # 1. Get or Create Client
    client = get_client_by_phone(db, appointment.client_phone)
    if not client:
        client = create_client(db, schemas.ClientCreate(name=appointment.client_name, phone=appointment.client_phone))
    
    # 2. Check Service Duration
    service = db.query(models.Service).filter(models.Service.id == appointment.service_id).first()
    end_time = appointment.start_time + timedelta(minutes=service.duration_minutes)

    # 3. Check Availability (Overlapping appointments for same service category)
    overlap = db.query(models.Appointment).join(models.Service).filter(
        models.Service.category == service.category,
        models.Appointment.start_time < end_time,
        models.Appointment.end_time > appointment.start_time,
        models.Appointment.status != models.AppointmentStatus.CANCELLED
    ).first()
    
    if overlap:
        return None # Conflict

    db_appointment = models.Appointment(
        client_id=client.id,
        service_id=service.id,
        start_time=appointment.start_time,
        end_time=end_time,
        is_walk_in=appointment.is_walk_in
    )
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment

def complete_appointment(db: Session, appointment_id: str):
    appt = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appt:
        return None
    
    appt.status = models.AppointmentStatus.COMPLETED
    
    # Auto-deduct credit
    balance = db.query(models.CreditBalance).filter(
        models.CreditBalance.client_id == appt.client_id,
        models.CreditBalance.service_id == appt.service_id
    ).first()
    
    if balance:
        if balance.is_monthly:
            if balance.expires_at < datetime.utcnow():
                # Monthly expired, should have been caught, but handle gracefully
                pass 
        elif balance.balance > 0:
            balance.balance -= 1
    
    db.commit()
    return appt
```

- [ ] **Step 2: Add endpoints to `src/main.py`**
```python
@app.post("/appointments/", response_model=schemas.Appointment)
def book_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(database.get_db)):
    db_appt = crud.create_appointment(db, appointment)
    if not db_appt:
        raise HTTPException(status_code=400, detail="Time slot unavailable")
    return db_appt

@app.patch("/appointments/{appointment_id}/complete")
def complete_appointment(appointment_id: str, db: Session = Depends(database.get_db)):
    appt = crud.complete_appointment(db, appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return {"status": "completed"}
```

- [ ] **Step 3: Commit**
```bash
git add src/crud.py src/main.py
git commit -m "feat: appointment booking and auto-deduction"
```

---

### Task 7: Final Testing & Verification

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write Integration Test**
```python
from fastapi.testclient import TestClient
from src.main import app
from src.database import Base, engine, SessionLocal
from src.models import ServiceCategory
import pytest

client = TestClient(app)

def test_full_workflow():
    # 1. Seed Service
    service_data = {"name": "UV Tanning", "category": "TANNING_UV", "duration_minutes": 20, "price_per_session": 25.0}
    resp = client.post("/services/", json=service_data)
    service_id = resp.json()["id"]

    # 2. Book Appointment
    booking_data = {
        "service_id": service_id,
        "start_time": "2026-05-06T10:00:00",
        "client_name": "John Doe",
        "client_phone": "1234567890",
        "is_walk_in": False
    }
    resp = client.post("/appointments/", json=booking_data)
    assert resp.status_code == 200
    appt_id = resp.json()["id"]

    # 3. Complete and Verify
    resp = client.patch(f"/appointments/{appt_id}/complete")
    assert resp.status_code == 200
```

- [ ] **Step 2: Run all tests**
Run: `pytest`

- [ ] **Step 3: Commit and Finish**
```bash
git add tests/test_integration.py
git commit -m "test: add integration test for full workflow"
```
