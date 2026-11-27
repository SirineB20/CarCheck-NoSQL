import json, os
import redis
from pathlib import Path
host=os.getenv('REDIS_HOST','localhost'); port=int(os.getenv('REDIS_PORT','6379'))
r=redis.Redis(host=host,port=port,decode_responses=True)
items=json.loads((Path(__file__).with_name('redis_seed.json')).read_text(encoding='utf-8'))
for item in items:
    r.set(item['key'],item['value'],ex=item['ttl_seconds'])
print(f'{len(items)} cles Redis initialisees')
