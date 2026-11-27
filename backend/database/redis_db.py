import redis
from backend.config import REDIS_URL

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=5)


def check_redis() -> bool:
    return bool(redis_client.ping())
