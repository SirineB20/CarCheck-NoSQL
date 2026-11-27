from fastapi import APIRouter, HTTPException, Query
from backend.database.mongodb import db
from backend.schemas import AppointmentCreate
from backend.utils import make_id, now_iso

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.get("")
def list_appointments(owner_id: str | None = None, car_id: str | None = None,
                      limit: int = Query(50, ge=1, le=200), skip: int = Query(0, ge=0)):
    query = {}
    if owner_id:
        query["owner_id"] = owner_id
    if car_id:
        query["car_id"] = car_id
    return list(db.appointments.find(query, {"_id": 0}).sort("appointment_date", 1).skip(skip).limit(limit))


@router.post("", status_code=201)
def create_appointment(payload: AppointmentCreate):
    car = db.cars.find_one({"car_id": payload.car_id})
    if not car:
        raise HTTPException(404, "Voiture introuvable")
    if car.get("owner_id") != payload.owner_id:
        raise HTTPException(403, "Cette voiture n'appartient pas à cet utilisateur")
    if not db.inspection_centers.find_one({"center_id": payload.center_id, "is_active": True}):
        raise HTTPException(404, "Centre technique introuvable ou inactif")
    appointment = payload.model_dump(mode="json")
    appointment.update(appointment_id=make_id("APT"), status="en_attente", created_at=now_iso())
    db.appointments.insert_one(appointment)
    return appointment
