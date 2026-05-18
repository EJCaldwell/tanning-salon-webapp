from datetime import datetime, time, timedelta
from sqlalchemy.orm import Session
from . import models, schemas

def get_client(db: Session, client_id: str):
    return db.query(models.Client).filter(models.Client.id == client_id).first()

def get_client_by_phone(db: Session, phone: str):
    return db.query(models.Client).filter(models.Client.phone == phone).first()

def create_client(db: Session, client: schemas.ClientCreate):
    existing_client = get_client_by_phone(db, client.phone)
    if existing_client:
        return existing_client

    db_client = models.Client(**client.model_dump())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

def get_service(db: Session, service_id: str):
    return db.query(models.Service).filter(models.Service.id == service_id).first()

def get_services(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Service).offset(skip).limit(limit).all()

def create_service(db: Session, service: schemas.ServiceCreate):
    db_service = models.Service(**service.model_dump())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

def get_plans(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.PricingPlan).offset(skip).limit(limit).all()

def get_plan(db: Session, plan_id: str):
    return db.query(models.PricingPlan).filter(models.PricingPlan.id == plan_id).first()

def create_plan(db: Session, plan: schemas.PricingPlanCreate):
    if not get_service(db, plan.service_id):
        return None

    db_plan = models.PricingPlan(**plan.model_dump())
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)
    return db_plan

def get_credit_balances(db: Session, client_id: str):
    return (
        db.query(models.CreditBalance)
        .filter(models.CreditBalance.client_id == client_id)
        .all()
    )

def purchase_plan(db: Session, client_id: str, plan_id: str):
    if not get_client(db, client_id):
        return None

    plan = get_plan(db, plan_id)
    if not plan:
        return None

    is_monthly = plan.credits == -1
    expires_at = datetime.utcnow() + timedelta(days=30) if is_monthly else None

    balance = (
        db.query(models.CreditBalance)
        .filter(
            models.CreditBalance.client_id == client_id,
            models.CreditBalance.service_id == plan.service_id,
        )
        .first()
    )

    if balance:
        if is_monthly:
            balance.balance = -1
            balance.is_monthly = True
            balance.expires_at = expires_at
        elif not balance.is_monthly:
            balance.balance += plan.credits
        else:
            balance.balance = plan.credits
            balance.is_monthly = False
            balance.expires_at = None
    else:
        balance = models.CreditBalance(
            client_id=client_id,
            service_id=plan.service_id,
            balance=plan.credits,
            is_monthly=is_monthly,
            expires_at=expires_at,
        )
        db.add(balance)

    db.commit()
    db.refresh(balance)
    return balance

def _appointment_overlaps_category(
    db: Session,
    service: models.Service,
    start_time: datetime,
    end_time: datetime,
):
    return (
        db.query(models.Appointment)
        .join(models.Service, models.Appointment.service_id == models.Service.id)
        .filter(
            models.Service.category == service.category,
            models.Appointment.status != models.AppointmentStatus.CANCELLED,
            models.Appointment.start_time < end_time,
            models.Appointment.end_time > start_time,
        )
        .first()
    )

def is_available(db: Session, service: models.Service, start_time: datetime, end_time: datetime):
    return _appointment_overlaps_category(db, service, start_time, end_time) is None

def get_available_slots(db: Session, service_id: str, date_value):
    service = get_service(db, service_id)
    if not service:
        return None

    slots = []
    current = datetime.combine(date_value, time(hour=9))
    close_time = datetime.combine(date_value, time(hour=17))
    interval = timedelta(minutes=30)
    duration = timedelta(minutes=service.duration_minutes)

    while current + duration <= close_time:
        end_time = current + duration
        if is_available(db, service, current, end_time):
            slots.append({"start_time": current, "end_time": end_time})
        current += interval

    return slots

def create_appointment(db: Session, appointment: schemas.AppointmentCreate):
    service = get_service(db, appointment.service_id)
    if not service:
        return None

    end_time = appointment.start_time + timedelta(minutes=service.duration_minutes)
    if not is_available(db, service, appointment.start_time, end_time):
        return None

    client = create_client(
        db,
        schemas.ClientCreate(
            name=appointment.client_name,
            phone=appointment.client_phone,
        ),
    )

    db_appointment = models.Appointment(
        client_id=client.id,
        service_id=service.id,
        start_time=appointment.start_time,
        end_time=end_time,
        is_walk_in=appointment.is_walk_in,
    )
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment

def get_appointment(db: Session, appointment_id: str):
    return db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()

def update_appointment_status(
    db: Session,
    appointment_id: str,
    status: models.AppointmentStatus,
):
    appointment = get_appointment(db, appointment_id)
    if not appointment:
        return None

    should_deduct = (
        status == models.AppointmentStatus.COMPLETED
        and appointment.status != models.AppointmentStatus.COMPLETED
    )
    appointment.status = status

    if should_deduct:
        balance = (
            db.query(models.CreditBalance)
            .filter(
                models.CreditBalance.client_id == appointment.client_id,
                models.CreditBalance.service_id == appointment.service_id,
            )
            .first()
        )
        now = datetime.utcnow()
        if balance and balance.is_monthly and balance.expires_at and balance.expires_at <= now:
            balance.is_monthly = False
            balance.balance = 0
        elif balance and not balance.is_monthly and balance.balance > 0:
            balance.balance -= 1

    db.commit()
    db.refresh(appointment)
    return appointment
