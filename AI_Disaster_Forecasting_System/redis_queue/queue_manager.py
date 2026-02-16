"""Redis Queue Manager"""
import redis
import json
import os

class QueueManager:
    def __init__(self):
        self.redis = redis.Redis(
            host=os.getenv("REDIS_HOST", "redis"),
            port=int(os.getenv("REDIS_PORT", 6379)),
            decode_responses=True
        )
    
    def push(self, queue_name, message):
        """Push message to queue"""
        self.redis.lpush(queue_name, json.dumps(message))
    
    def pop(self, queue_name):
        """Pop message from queue"""
        message = self.redis.rpop(queue_name)
        return json.loads(message) if message else None
    
    def publish(self, channel, message):
        """Publish to channel"""
        self.redis.publish(channel, json.dumps(message))