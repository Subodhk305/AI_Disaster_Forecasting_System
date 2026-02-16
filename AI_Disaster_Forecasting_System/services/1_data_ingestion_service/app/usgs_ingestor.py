"""
USGS Earthquake Data Ingestion
API: https://earthquake.usgs.gov/fdsnws/event/1/
"""
import requests
from datetime import datetime, timedelta
from sqlalchemy import create_engine
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class USGSIngestor:
    """Ingest earthquake data from USGS"""
    
    def __init__(self):
        self.base_url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
        self.db_url = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
        self.engine = create_engine(self.db_url)
    
    def fetch_data(self, days_back=7, min_magnitude=4.0):
        """Fetch earthquake data"""
        start_time = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        end_time = datetime.now().strftime("%Y-%m-%d")
        
        params = {
            "format": "geojson",
            "starttime": start_time,
            "endtime": end_time,
            "minmagnitude": min_magnitude,
            "orderby": "time"
        }
        
        logger.info(f"Fetching USGS data from {start_time} to {end_time}")
        response = requests.get(self.base_url, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        features = data.get("features", [])
        logger.info(f"Retrieved {len(features)} earthquake events")
        
        return features
    
    def ingest(self, features):
        """Ingest features into database"""
        count = 0
        with self.engine.connect() as conn:
            for feature in features:
                props = feature['properties']
                coords = feature['geometry']['coordinates']
                
                # Insert or update
                conn.execute("""
                    INSERT INTO seismic_events (
                        id, magnitude, depth, longitude, latitude, location,
                        place, event_time, updated_time, status, magnitude_type,
                        felt_reports, cdi, mmi, tsunami, significance
                    ) VALUES (%s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                              %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        updated_time = EXCLUDED.updated_time,
                        status = EXCLUDED.status
                """, (
                    feature['id'],
                    props['mag'],
                    coords[2],  # depth
                    coords[0],  # longitude
                    coords[1],  # latitude
                    coords[0],
                    coords[1],
                    props.get('place'),
                    datetime.fromtimestamp(props['time'] / 1000),
                    datetime.fromtimestamp(props['updated'] / 1000) if props.get('updated') else None,
                    props.get('status'),
                    props.get('magType'),
                    props.get('felt'),
                    props.get('cdi'),
                    props.get('mmi'),
                    props.get('tsunami') == 1,
                    props.get('sig')
                ))
                count += 1
            conn.commit()
        
        logger.info(f"Ingested {count} events into database")
        return count

def run_usgs_ingestion():
    """Main ingestion function"""
    ingestor = USGSIngestor()
    features = ingestor.fetch_data(days_back=7, min_magnitude=4.0)
    ingestor.ingest(features)
    logger.info("USGS ingestion completed")

if __name__ == "__main__":
    run_usgs_ingestion()
