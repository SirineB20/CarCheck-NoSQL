from datetime import date
from fastapi import APIRouter, HTTPException, Query
from backend.database.cassandra import get_cassandra_session

router = APIRouter(prefix="/telemetry", tags=["Vehicle telemetry - Cassandra"])


@router.get("/{car_id}")
def get_telemetry(car_id: str, event_day: date = Query(...)):
    query = """SELECT car_id, event_day, event_time, log_id, engine_rpm,
                      vehicle_speed_kmh, engine_temp_c, battery_voltage_v,
                      engine_load_pct, throttle_pct, diagnostic_code
               FROM vehicle_telemetry_by_car_day
               WHERE car_id=%s AND event_day=%s"""
    try:
        rows = get_cassandra_session().execute(query, (car_id, event_day))
        return [{k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in row._asdict().items()} for row in rows]
    except Exception as exc:
        raise HTTPException(503, f"Lecture Cassandra impossible : {exc}")
