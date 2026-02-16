"""
Main Preprocessing Pipeline
Consumes from Redis queue and preprocesses data
"""
import redis
import json
import os
import time
import logging
from feature_engineering import extract_features
from smote_handler import apply_smote
from scaling import scale_features

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

def process_record(record_type, record_id):
    """Process single record"""
    logger.info(f"Processing {record_type}: {record_id}")
    
    # Extract features
    features = extract_features(record_type, record_id)
    
    # Scale
    scaled = scale_features(features)
    
    # Store preprocessed features
    # ... save to database
    
    return scaled

def main():
    """Main preprocessing loop"""
    logger.info("Preprocessing service started")
    
    while True:
        try:
            # Pop from queue
            message = redis_client.rpop("preprocessing_queue")
            
            if message:
                data = json.loads(message)
                process_record(data['type'], data['id'])
            else:
                time.sleep(1)
        
        except Exception as e:
            logger.error(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
