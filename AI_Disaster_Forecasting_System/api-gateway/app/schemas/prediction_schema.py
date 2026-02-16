"""
Prediction Request/Response Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from datetime import datetime

class LocationInput(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

class PredictionRequest(BaseModel):
    location: LocationInput
    disaster_type: Optional[str] = None  # If None, predict all types
    time_window_days: int = Field(7, ge=1, le=30)
    include_shap: bool = False
    include_uncertainty: bool = False

class PredictionResponse(BaseModel):
    prediction_id: str
    disaster_type: str
    probability: float
    severity_score: float
    severity_class: str
    magnitude_estimate: Optional[float]
    confidence_interval: Optional[List[float]]
    affected_radius_km: float
    forecast_time: datetime
    shap_values: Optional[Dict] = None
    uncertainty_score: Optional[float] = None
    location: LocationInput
    created_at: datetime

class PredictionListResponse(BaseModel):
    predictions: List[PredictionResponse]
    total: int
    page: int
    page_size: int
