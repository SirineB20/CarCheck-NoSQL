from fastapi import APIRouter
from backend.database.mongodb import check_mongodb
from backend.database.cassandra import check_cassandra
from backend.database.redis_db import check_redis
from backend.database.neo4j_db import check_neo4j

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():
    checks = {}
    for name, fn in [
        ("mongodb", check_mongodb),
        ("cassandra", check_cassandra),
        ("redis", check_redis),
        ("neo4j", check_neo4j),
    ]:
        try:
            fn()
            checks[name] = "ok"
        except Exception as exc:
            checks[name] = f"error: {type(exc).__name__}: {exc}"
    return {"status": "ok" if all(v == "ok" for v in checks.values()) else "degraded", "databases": checks}
