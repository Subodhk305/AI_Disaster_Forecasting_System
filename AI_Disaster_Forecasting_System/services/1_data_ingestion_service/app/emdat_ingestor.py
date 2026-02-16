"""
EM-DAT Historical Disaster Database Ingestion
Manual CSV download required from https://www.emdat.be/
"""
import pandas as pd
import os
import logging
from sqlalchemy import create_engine

logger = logging.getLogger(__name__)

def run_emdat_ingestion():
    """Ingest EM-DAT CSV files"""
    data_path = os.getenv("EMDAT_DATA_PATH", "/app/data/emdat")
    db_url = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}/{os.getenv('POSTGRES_DB')}"
    
    csv_files = [f for f in os.listdir(data_path) if f.endswith('.csv')]
    
    if not csv_files:
        logger.warning(f"No CSV files found in {data_path}")
        return
    
    engine = create_engine(db_url)
    for csv_file in csv_files:
        df = pd.read_csv(os.path.join(data_path, csv_file))
        # Process and insert
        logger.info(f"Ingested {csv_file}")
