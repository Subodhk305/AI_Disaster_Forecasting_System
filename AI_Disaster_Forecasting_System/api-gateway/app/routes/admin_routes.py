"""
Admin Routes for System Management
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.dependencies import get_db
from app.auth import require_role
from pydantic import BaseModel

router = APIRouter()

class DepotCreate(BaseModel):
    name: str
    latitude: float
    longitude: float
    capacity_medical: int = 0
    capacity_food: int = 0
    capacity_water: int = 0
    capacity_shelter: int = 0
    capacity_personnel: int = 0

class DepotResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    operational_status: str

@router.post("/depots", response_model=DepotResponse)
async def create_depot(
    depot: DepotCreate,
    current_user = Depends(require_role(['admin'])),
    db: Session = Depends(get_db)
):
    """Create new resource depot (Admin only)"""
    result = db.execute("""
        INSERT INTO resource_depots (
            name, latitude, longitude, location,
            capacity_medical, capacity_food, capacity_water,
            capacity_shelter, capacity_personnel
        ) VALUES (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                  %s, %s, %s, %s, %s)
        RETURNING id, name, latitude, longitude, operational_status
    """, (
        depot.name, depot.latitude, depot.longitude,
        depot.longitude, depot.latitude,
        depot.capacity_medical, depot.capacity_food, depot.capacity_water,
        depot.capacity_shelter, depot.capacity_personnel
    ))
    db.commit()
    return result.fetchone()

@router.get("/depots", response_model=List[DepotResponse])
async def list_depots(
    current_user = Depends(require_role(['admin', 'operator'])),
    db: Session = Depends(get_db)
):
    """List all depots"""
    results = db.execute("SELECT * FROM resource_depots ORDER BY name").fetchall()
    return results

@router.get("/system/stats")
async def get_system_stats(
    current_user = Depends(require_role(['admin'])),
    db: Session = Depends(get_db)
):
    """Get system statistics"""
    stats = {
        "total_predictions": db.execute("SELECT COUNT(*) as count FROM predictions").fetchone()['count'],
        "active_alerts": db.execute("SELECT COUNT(*) as count FROM alerts WHERE is_active = true").fetchone()['count'],
        "total_depots": db.execute("SELECT COUNT(*) as count FROM resource_depots").fetchone()['count'],
        "total_users": db.execute("SELECT COUNT(*) as count FROM users").fetchone()['count'],
    }
    return stats
