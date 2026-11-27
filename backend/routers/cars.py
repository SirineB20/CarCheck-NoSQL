from fastapi import APIRouter, HTTPException, Query
from backend.database.mongodb import db
from backend.schemas import CarCreate, CarUpdate
from backend.utils import make_id, now_iso

router = APIRouter(prefix="/cars", tags=["Cars"])


@router.get("")
def list_cars(owner_id: str | None = None, brand: str | None = None,
              limit: int = Query(50, ge=1, le=200), skip: int = Query(0, ge=0)):
    query = {}
    if owner_id:
        query["owner_id"] = owner_id
    if brand:
        query["brand"] = {"$regex": brand, "$options": "i"}
    return list(db.cars.find(query, {"_id": 0}).skip(skip).limit(limit))


@router.get("/{car_id}")
def get_car(car_id: str):
    car = db.cars.find_one({"car_id": car_id}, {"_id": 0})
    if not car:
        raise HTTPException(404, "Voiture introuvable")
    car["images"] = list(db.car_images.find({"car_id": car_id}, {"_id": 0}))
    return car


@router.post("", status_code=201)
def create_car(payload: CarCreate):
    if not db.users.find_one({"user_id": payload.owner_id}):
        raise HTTPException(404, "Propriétaire introuvable")
    if db.cars.find_one({"registration_number": payload.registration_number}):
        raise HTTPException(409, "Cette immatriculation existe déjà")
    car = payload.model_dump()
    car.update(car_id=make_id("CAR"), created_at=now_iso(), image_ids=[])
    db.cars.insert_one(car)
    return car


@router.patch("/{car_id}")
def update_car(car_id: str, payload: CarUpdate):
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(400, "Aucune modification fournie")
    result = db.cars.update_one({"car_id": car_id}, {"$set": changes})
    if result.matched_count == 0:
        raise HTTPException(404, "Voiture introuvable")
    return db.cars.find_one({"car_id": car_id}, {"_id": 0})


@router.delete("/{car_id}", status_code=204)
def delete_car(car_id: str):
    if not db.cars.find_one({"car_id": car_id}):
        raise HTTPException(404, "Voiture introuvable")
    if db.technical_visits.count_documents({"car_id": car_id}) > 0:
        raise HTTPException(409, "Suppression impossible : cette voiture possède un historique de visites")
    db.cars.delete_one({"car_id": car_id})
    return None
