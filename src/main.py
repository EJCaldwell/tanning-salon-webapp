from datetime import date
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .database import engine, Base, get_db
from . import models, schemas, crud

Base.metadata.create_all(bind=engine)

tags_metadata = [
    {
        "name": "Health",
        "description": "Basic service checks.",
    },
    {
        "name": "Clients",
        "description": "Client records and lookup by phone number.",
    },
    {
        "name": "Catalog",
        "description": "Salon services and pricing plans.",
    },
    {
        "name": "Credits",
        "description": "Plan purchases and remaining credit balances.",
    },
    {
        "name": "Appointments",
        "description": "Availability, booking, and appointment status updates.",
    },
]

app = FastAPI(
    title="Tanning Salon API",
    description="Backend for managing tanning salon clients, services, pricing plans, credits, and appointments.",
    version="1.0.0",
    openapi_tags=tags_metadata,
    swagger_ui_parameters={
        "operationsSorter": "alpha",
        "tagsSorter": "alpha",
        "docExpansion": "none",
        "displayRequestDuration": True,
    },
)

@app.get("/health", tags=["Health"], summary="Health check")
def health_check():
    return {"status": "ok"}

@app.post(
    "/clients/",
    response_model=schemas.Client,
    tags=["Clients"],
    summary="Create or retrieve a client",
    description="Creates a client, or returns the existing record when the phone number is already registered.",
)
def create_client(client: schemas.ClientCreate, db: Session = Depends(get_db)):
    return crud.create_client(db=db, client=client)

@app.get(
    "/clients/{client_id}",
    response_model=schemas.Client,
    tags=["Clients"],
    summary="Get a client",
)
def read_client(client_id: str, db: Session = Depends(get_db)):
    db_client = crud.get_client(db, client_id=client_id)
    if not db_client:
        raise HTTPException(status_code=404, detail="Client not found")
    return db_client

@app.get(
    "/services/",
    response_model=List[schemas.Service],
    tags=["Catalog"],
    summary="List services",
)
def read_services(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    services = crud.get_services(db, skip=skip, limit=limit)
    return services

@app.post(
    "/services/",
    response_model=schemas.Service,
    tags=["Catalog"],
    summary="Create a service",
)
def create_service(service: schemas.ServiceCreate, db: Session = Depends(get_db)):
    return crud.create_service(db=db, service=service)

@app.get(
    "/plans/",
    response_model=List[schemas.PricingPlan],
    tags=["Catalog"],
    summary="List pricing plans",
)
def read_plans(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_plans(db, skip=skip, limit=limit)

@app.post(
    "/plans/",
    response_model=schemas.PricingPlan,
    tags=["Catalog"],
    summary="Create a pricing plan",
)
def create_plan(plan: schemas.PricingPlanCreate, db: Session = Depends(get_db)):
    db_plan = crud.create_plan(db=db, plan=plan)
    if not db_plan:
        raise HTTPException(status_code=404, detail="Service not found")
    return db_plan

@app.post(
    "/clients/{client_id}/purchase",
    response_model=schemas.CreditBalance,
    tags=["Credits"],
    summary="Purchase a plan",
)
def purchase_plan(
    client_id: str,
    purchase: schemas.PlanPurchase,
    db: Session = Depends(get_db),
):
    balance = crud.purchase_plan(db, client_id=client_id, plan_id=purchase.plan_id)
    if not balance:
        raise HTTPException(status_code=404, detail="Plan or Client not found")
    return balance

@app.post(
    "/clients/{client_id}/purchase/{plan_id}",
    response_model=schemas.CreditBalance,
    tags=["Credits"],
    summary="Purchase a plan by path",
    include_in_schema=False,
)
def purchase_plan_by_path(client_id: str, plan_id: str, db: Session = Depends(get_db)):
    balance = crud.purchase_plan(db, client_id=client_id, plan_id=plan_id)
    if not balance:
        raise HTTPException(status_code=404, detail="Plan or Client not found")
    return balance

@app.get(
    "/clients/{client_id}/credits",
    response_model=List[schemas.CreditBalance],
    tags=["Credits"],
    summary="List client credits",
)
def read_client_credits(client_id: str, db: Session = Depends(get_db)):
    if not crud.get_client(db, client_id=client_id):
        raise HTTPException(status_code=404, detail="Client not found")
    return crud.get_credit_balances(db, client_id=client_id)

@app.get(
    "/appointments/available",
    response_model=List[schemas.AvailableSlot],
    tags=["Appointments"],
    summary="List available slots",
)
def read_available_appointments(
    service_id: str,
    date: date,
    db: Session = Depends(get_db),
):
    slots = crud.get_available_slots(db, service_id=service_id, date_value=date)
    if slots is None:
        raise HTTPException(status_code=404, detail="Service not found")
    return slots

@app.post(
    "/appointments/",
    response_model=schemas.Appointment,
    tags=["Appointments"],
    summary="Book an appointment",
)
def create_appointment(
    appointment: schemas.AppointmentCreate,
    db: Session = Depends(get_db),
):
    db_appointment = crud.create_appointment(db=db, appointment=appointment)
    if not db_appointment:
        raise HTTPException(status_code=400, detail="Time slot unavailable or service not found")
    return db_appointment

@app.patch(
    "/appointments/{appointment_id}/status",
    response_model=schemas.Appointment,
    tags=["Appointments"],
    summary="Update appointment status",
    description="When the status changes to COMPLETED, one paid-pack credit is deducted for that service.",
)
def update_appointment_status(
    appointment_id: str,
    status_update: schemas.AppointmentStatusUpdate,
    db: Session = Depends(get_db),
):
    appointment = crud.update_appointment_status(
        db=db,
        appointment_id=appointment_id,
        status=status_update.status,
    )
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment

@app.patch(
    "/appointments/{appointment_id}/complete",
    response_model=schemas.Appointment,
    tags=["Appointments"],
    summary="Complete an appointment",
    include_in_schema=False,
)
def complete_appointment(appointment_id: str, db: Session = Depends(get_db)):
    appointment = crud.update_appointment_status(
        db=db,
        appointment_id=appointment_id,
        status=models.AppointmentStatus.COMPLETED,
    )
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment

@app.get("/hello")
async def hello(db: Session = Depends(get_db)):
    result = db.query(models.Client).all()
    return result
