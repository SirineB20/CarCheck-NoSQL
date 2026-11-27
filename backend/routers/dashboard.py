import json
from fastapi import APIRouter
from backend.database.mongodb import db
from backend.database.redis_db import redis_client

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
CACHE_KEY = "dashboard:summary:api"
CACHE_TTL = 60


@router.get("/summary")
def dashboard_summary():
    cached = redis_client.get(CACHE_KEY)
    if cached:
        result = json.loads(cached)
        result["cache"] = "HIT"
        return result

    total_cars = db.cars.count_documents({})
    total_visits = db.technical_visits.count_documents({})
    total_defects = db.defects.count_documents({})
    total_repairs = db.repairs.count_documents({})
    total_appointments = db.appointments.count_documents({})

    results = list(db.technical_visits.aggregate([
        {"$group": {"_id": "$result", "total": {"$sum": 1}}},
        {"$sort": {"total": -1}}
    ]))
    result_counts = {row["_id"]: row["total"] for row in results}
    data = {
        "total_cars": total_cars,
        "total_visits": total_visits,
        "total_defects": total_defects,
        "total_repairs": total_repairs,
        "total_appointments": total_appointments,
        "visits_by_result": result_counts,
        "cache": "MISS"
    }
    redis_payload = {k: v for k, v in data.items() if k != "cache"}
    redis_client.setex(CACHE_KEY, CACHE_TTL, json.dumps(redis_payload, ensure_ascii=False))
    return data
