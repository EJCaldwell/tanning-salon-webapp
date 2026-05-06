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
