from fastapi import APIRouter, HTTPException, Query
from backend.database.mongodb import db
from backend.schemas import VisitCreate
from backend.services.inspection_service import build_visit_document, build_inspection_report

router = APIRouter(prefix="/visits", tags=["Technical visits"])


@router.get("")
def list_visits(car_id: str | None = None, result: str | None = None,
                limit: int = Query(50, ge=1, le=200), skip: int = Query(0, ge=0)):
    query = {}
    if car_id:
        query["car_id"] = car_id
    if result:
        query["result"] = result
    return list(db.technical_visits.find(query, {"_id": 0}).sort("visit_date", -1).skip(skip).limit(limit))


@router.get("/{visit_id}")
def get_visit(visit_id: str):
    visit = db.technical_visits.find_one({"visit_id": visit_id}, {"_id": 0})
    if not visit:
        raise HTTPException(404, "Visite introuvable")
    defects = list(db.defects.find({"visit_id": visit_id}, {"_id": 0}))
    images = list(db.car_images.find({"visit_id": visit_id}, {"_id": 0}))
    return build_inspection_report(visit, defects, images)


@router.post("", status_code=201)
def create_visit(payload: VisitCreate):
    car = db.cars.find_one({"car_id": payload.car_id})
    if not car:
        raise HTTPException(404, "Voiture introuvable")
    if car.get("owner_id") != payload.owner_id:
        raise HTTPException(400, "Le propriétaire ne correspond pas à la voiture")
    if not db.inspection_centers.find_one({"center_id": payload.center_id}):
        raise HTTPException(404, "Centre technique introuvable")
    visit = build_visit_document(payload.model_dump(mode="json"))
    db.technical_visits.insert_one(visit)
    db.cars.update_one({"car_id": payload.car_id}, {"$set": {"current_mileage_km": payload.mileage_km}})
    return visit
