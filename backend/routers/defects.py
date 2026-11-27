from fastapi import APIRouter, HTTPException, Query
from backend.database.mongodb import db
from backend.schemas import DefectCreate
from backend.utils import make_id

router = APIRouter(prefix="/defects", tags=["Defects"])


@router.get("")
def list_defects(car_id: str | None = None, visit_id: str | None = None,
                 severity: str | None = None, limit: int = Query(100, ge=1, le=500)):
    query = {}
    if car_id:
        query["car_id"] = car_id
    if visit_id:
        query["visit_id"] = visit_id
    if severity:
        query["severity"] = severity
    return list(db.defects.find(query, {"_id": 0}).limit(limit))


@router.post("", status_code=201)
def create_defect(payload: DefectCreate):
    visit = db.technical_visits.find_one({"visit_id": payload.visit_id, "car_id": payload.car_id})
    if not visit:
        raise HTTPException(404, "Visite ou voiture correspondante introuvable")
    defect = payload.model_dump()
    defect["defect_id"] = make_id("DEF")
    defect["detected_at"] = visit.get("visit_date")
    db.defects.insert_one(defect)
    db.technical_visits.update_one({"visit_id": payload.visit_id}, {"$addToSet": {"defect_ids": defect["defect_id"]}})
    return defect
