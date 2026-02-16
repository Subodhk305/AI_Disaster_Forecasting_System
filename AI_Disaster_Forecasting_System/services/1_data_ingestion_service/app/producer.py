"""
Redis Queue Producer for preprocessing pipeline
"""
import redis
import json
import os

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

def push_to_preprocessing_queue(record_type, record_id):
    """Push record to preprocessing queue"""
    message = {"type": record_type, "id": record_id}
    redis_client.lpush("preprocessing_queue", json.dumps(message))
