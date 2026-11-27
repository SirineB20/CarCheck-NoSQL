from fastapi import APIRouter, HTTPException, Query
from backend.database.mongodb import db
from backend.schemas import RepairCreate
from backend.utils import make_id

router = APIRouter(prefix="/repairs", tags=["Repairs"])


@router.get("")
def list_repairs(car_id: str | None = None, defect_id: str | None = None,
                limit: int = Query(100, ge=1, le=500)):
    query = {}
    if car_id:
        query["car_id"] = car_id
    if defect_id:
        query["defect_id"] = defect_id
    return list(db.repairs.find(query, {"_id": 0}).limit(limit))


@router.post("", status_code=201)
def create_repair(payload: RepairCreate):
    defect = db.defects.find_one({"defect_id": payload.defect_id, "visit_id": payload.visit_id, "car_id": payload.car_id})
    if not defect:
        raise HTTPException(404, "Défaut associé introuvable")
    if not db.garages.find_one({"garage_id": payload.garage_id, "is_active": True}):
        raise HTTPException(404, "Garage introuvable ou inactif")
    repair = payload.model_dump(mode="json")
    repair["repair_id"] = make_id("REP")
    db.repairs.insert_one(repair)
    if repair["status"] == "terminee":
        db.defects.update_one({"defect_id": payload.defect_id}, {"$set": {"status": "repare"}})
    return repair
