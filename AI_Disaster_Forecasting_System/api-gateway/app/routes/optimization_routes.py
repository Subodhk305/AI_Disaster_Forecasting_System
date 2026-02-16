"""
Resource Optimization Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx
import uuid

from app.dependencies import get_db
from app.auth import get_current_user, require_role
from app.schemas.optimization_schema import (
    OptimizationRequest,
    OptimizationResponse
)

router = APIRouter()

@router.post("/", response_model=OptimizationResponse)
async def optimize_resources(
    request: OptimizationRequest,
    current_user = Depends(require_role(['admin', 'operator'])),
    db: Session = Depends(get_db)
):
    """
    Optimize resource allocation using Linear Programming
    
    Calls Optimization Service microservice
    """
    optimization_id = f"opt_{uuid.uuid4().hex[:12]}"
    
    # Verify prediction exists
    prediction = db.execute(
        "SELECT * FROM predictions WHERE id = %s",
        (request.prediction_id,)
    ).fetchone()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    # Get available depots
    if request.available_depots:
        depot_query = "SELECT * FROM resource_depots WHERE id = ANY(%s) AND operational_status = 'active'"
        depots = db.execute(depot_query, (request.available_depots,)).fetchall()
    else:
        depots = db.execute("SELECT * FROM resource_depots WHERE operational_status = 'active'").fetchall()
    
    # Call Optimization Service
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://optimization:8000/optimize",
            json={
                "optimization_id": optimization_id,
                "prediction_id": request.prediction_id,
                "affected_areas": [area.dict() for area in request.affected_areas],
                "depots": [dict(d) for d in depots],
                "cost_weight": request.cost_weight,
                "time_weight": request.time_weight
            },
            timeout=60.0
        )
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Optimization service error")
        
        optimization_data = response.json()
    
    # Save allocations to database
    for allocation in optimization_data['allocations']:
        db.execute("""
            INSERT INTO resource_allocations (
                id, prediction_id, depot_id, medical_allocated,
                food_allocated, water_allocated, shelter_allocated,
                personnel_allocated, total_cost, transport_cost,
                route_distance_km, optimization_method, solve_time_seconds,
                created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            f"{optimization_id}_alloc_{allocation['depot_id']}",
            request.prediction_id,
            allocation['depot_id'],
            allocation['resources']['medical'],
            allocation['resources']['food'],
            allocation['resources']['water'],
            allocation['resources']['shelter'],
            allocation['resources']['personnel'],
            allocation['cost'],
            allocation['cost'],  # transport_cost
            allocation['distance_km'],
            optimization_data['method'],
            optimization_data['solve_time_seconds'],
            current_user['id']
        ))
    
    db.commit()
    
    return OptimizationResponse(**optimization_data)
