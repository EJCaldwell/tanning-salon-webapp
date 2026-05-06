from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from .models import ServiceCategory, AppointmentStatus

class ClientBase(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None

class ClientCreate(ClientBase):
    pass

class Client(ClientBase):
    id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ServiceBase(BaseModel):
    name: str
    category: ServiceCategory
    duration_minutes: int
    price_per_session: float

class ServiceCreate(ServiceBase):
    pass

class Service(ServiceBase):
    id: str

    model_config = ConfigDict(from_attributes=True)

class PricingPlanBase(BaseModel):
    service_id: str
    name: str
    credits: int
    price: float

class PricingPlanCreate(PricingPlanBase):
    pass

class PricingPlan(PricingPlanBase):
    id: str

    model_config = ConfigDict(from_attributes=True)

class AppointmentBase(BaseModel):
    client_id: str
    service_id: str
    start_time: datetime
    end_time: datetime
    status: AppointmentStatus = AppointmentStatus.SCHEDULED
    is_walk_in: bool = False

class AppointmentCreate(AppointmentBase):
    pass

class Appointment(AppointmentBase):
    id: str

    model_config = ConfigDict(from_attributes=True)
