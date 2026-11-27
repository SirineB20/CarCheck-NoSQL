from datetime import datetime, date
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = None
    city: str | None = None
    role: str = "proprietaire"


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str | None = None
    phone: str | None = None
    city: str | None = None
    role: str | None = None


class CarCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    owner_id: str
    brand: str
    model: str
    manufacturing_year: int = Field(ge=1950, le=2035)
    registration_number: str
    vin: str
    fuel_type: str | None = None
    transmission: str | None = None
    engine_capacity_cc: int | None = Field(default=None, ge=0)
    current_mileage_km: int = Field(default=0, ge=0)
    color: str | None = None


class CarUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current_mileage_km: int | None = Field(default=None, ge=0)
    color: str | None = None
    fuel_type: str | None = None
    transmission: str | None = None


class AppointmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    car_id: str
    owner_id: str
    center_id: str
    appointment_date: datetime
    service_type: str = "visite_periodique"


class CheckItem(BaseModel):
    category: str
    metric: str
    label: str
    value: Any
    unit: str
    status: str


class VisitCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    car_id: str
    owner_id: str
    center_id: str
    technician_id: str | None = None
    visit_date: datetime
    mileage_km: int = Field(ge=0)
    result: str
    score: int = Field(ge=0, le=100)
    checks: list[CheckItem] = Field(default_factory=list)
    estimated_total_repair_cost_tnd: float = Field(default=0, ge=0)
    next_visit_due: date | None = None
    image_ids: list[str] = Field(default_factory=list)


class DefectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    visit_id: str
    car_id: str
    category: str
    code: str
    description: str
    severity: str
    status: str = "a_traiter"


class RepairCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    defect_id: str
    visit_id: str
    car_id: str
    garage_id: str
    repair_date: datetime
    description: str
    cost_tnd: float = Field(ge=0)
    duration_hours: float = Field(ge=0)
    status: str = "devis_en_attente"
    warranty_days: int = Field(default=0, ge=0)


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = None
    city: str | None = None


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str
