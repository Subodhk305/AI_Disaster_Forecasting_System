"""
Prediction API Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import httpx
from datetime import datetime
import uuid

from app.dependencies import get_db, get_redis
from app.auth import get_current_user
from app.schemas.prediction_schema import (
    PredictionRequest,
    PredictionResponse,
    PredictionListResponse
)

router = APIRouter()

@router.post("/", response_model=PredictionResponse)
async def create_prediction(
    request: PredictionRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate disaster prediction for given location
    
    Calls AI Prediction Service microservice
    """
    prediction_id = f"pred_{uuid.uuid4().hex[:12]}"
    
    # Call AI Prediction Service
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://ai_prediction:8000/predict",
            json={
                "prediction_id": prediction_id,
                "latitude": request.location.latitude,
                "longitude": request.location.longitude,
                "disaster_type": request.disaster_type,
                "time_window_days": request.time_window_days,
                "include_shap": request.include_shap,
                "include_uncertainty": request.include_uncertainty
            },
            timeout=30.0
        )
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Prediction service error")
        
        prediction_data = response.json()
    
    # Save to database
    db.execute("""
        INSERT INTO predictions (
            id, disaster_type, latitude, longitude, location,
            probability, severity_score, severity_class,
            magnitude_estimate, confidence_lower, confidence_upper,
            affected_radius_km, forecast_time, time_window_days,
            shap_values, uncertainty_score, created_by
        ) VALUES (%s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                  %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        prediction_id,
        prediction_data['disaster_type'],
        request.location.latitude,
        request.location.longitude,
        request.location.longitude,
        request.location.latitude,
        prediction_data['probability'],
        prediction_data['severity_score'],
        prediction_data['severity_class'],
        prediction_data.get('magnitude_estimate'),
        prediction_data.get('confidence_interval', [None, None])[0],
        prediction_data.get('confidence_interval', [None, None])[1],
        prediction_data['affected_radius_km'],
        prediction_data['forecast_time'],
        request.time_window_days,
        prediction_data.get('shap_values'),
        prediction_data.get('uncertainty_score'),
        current_user['id']
    ))
    db.commit()
    
    # Publish to Redis for real-time alerts if high probability
    if prediction_data['probability'] >= 0.7:
        redis_client = get_redis()
        redis_client.publish('disaster_alerts', {
            'type': 'new_prediction',
            'data': prediction_data
        })
    
    return PredictionResponse(**prediction_data)

@router.get("/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get prediction by ID"""
    result = db.execute(
        "SELECT * FROM predictions WHERE id = %s",
        (prediction_id,)
    ).fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    return result

@router.get("/", response_model=PredictionListResponse)
async def list_predictions(
    skip: int = 0,
    limit: int = 20,
    disaster_type: str = None,
    min_probability: float = 0.0,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """List predictions with filters"""
    query = "SELECT * FROM predictions WHERE probability >= %s"
    params = [min_probability]
    
    if disaster_type:
        query += " AND disaster_type = %s"
        params.append(disaster_type)
    
    query += " ORDER BY prediction_time DESC LIMIT %s OFFSET %s"
    params.extend([limit, skip])
    
    results = db.execute(query, params).fetchall()
    
    # Get total count
    count_query = "SELECT COUNT(*) as total FROM predictions WHERE probability >= %s"
    count_params = [min_probability]
    if disaster_type:
        count_query += " AND disaster_type = %s"
        count_params.append(disaster_type)
    
    total = db.execute(count_query, count_params).fetchone()['total']
    
    return {
        "predictions": results,
        "total": total,
        "page": skip // limit + 1,
        "page_size": limit
    }
