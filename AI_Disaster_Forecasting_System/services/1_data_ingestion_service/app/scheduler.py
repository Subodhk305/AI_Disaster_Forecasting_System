"""
Scheduled data ingestion tasks
"""
import schedule
import time
import logging
from usgs_ingestor import run_usgs_ingestion
from noaa_ingestor import run_noaa_ingestion

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Schedule tasks
schedule.every(1).hours.do(run_usgs_ingestion)
schedule.every(6).hours.do(run_noaa_ingestion)

logger.info("Scheduler started")

while True:
    schedule.run_pending()
    time.sleep(60)
