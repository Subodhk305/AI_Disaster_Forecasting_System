"""
AI Prediction Service - Inference API
Hybrid CNN-LSTM-XGBoost Model
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import numpy as np

from model_loader import load_hybrid_model
from shap_explainer import get_shap_explanation
from uncertainty import estimate_uncertainty

app = FastAPI(title="AI Prediction Service")

# Load models at startup
models = load_hybrid_model()

class PredictionRequest(BaseModel):
    prediction_id: str
    latitude: float
    longitude: float
    disaster_type: Optional[str] = None
    time_window_days: int = 7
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
    forecast_time: str
    shap_values: Optional[Dict] = None
    uncertainty_score: Optional[float] = None

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Generate disaster prediction using hybrid model
    
    Research Paper Implementation:
    - CNN (ResNet-50) for satellite imagery
    - LSTM for time-series seismic/weather
    - Feature fusion
    - XGBoost final classifier
    """
    try:
        # Prepare input features
        features = prepare_features(request.latitude, request.longitude)
        
        # CNN forward pass
        cnn_features = models['cnn'](features['satellite_image'])
        
        # LSTM forward pass
        lstm_features = models['lstm'](features['time_series'])
        
        # Feature fusion
        fused_features = np.concatenate([cnn_features, lstm_features])
        
        # XGBoost prediction
        prediction = models['xgboost'].predict_proba(fused_features.reshape(1, -1))[0]
        
        # Get disaster type with highest probability
        disaster_types = ['earthquake', 'flood', 'hurricane', 'wildfire']
        max_idx = np.argmax(prediction)
        disaster_type = disaster_types[max_idx]
        probability = float(prediction[max_idx])
        
        # Calculate severity
        severity_score = calculate_severity(probability, features)
        severity_class = get_severity_class(severity_score)
        
        # Magnitude estimate (for earthquakes)
        magnitude = estimate_magnitude(features) if disaster_type == 'earthquake' else None
        
        # Confidence interval (MC Dropout)
        confidence_interval = None
        if request.include_uncertainty:
            lower, upper = estimate_uncertainty(models, features)
            confidence_interval = [float(lower), float(upper)]
        
        # SHAP explanation
        shap_values = None
        if request.include_shap:
            shap_values = get_shap_explanation(models['xgboost'], fused_features)
        
        # Forecast time
        forecast_time = (datetime.now() + timedelta(days=request.time_window_days/2)).isoformat()
        
        return PredictionResponse(
            prediction_id=request.prediction_id,
            disaster_type=disaster_type,
            probability=probability,
            severity_score=severity_score,
            severity_class=severity_class,
            magnitude_estimate=magnitude,
            confidence_interval=confidence_interval,
            affected_radius_km=calculate_affected_radius(severity_score),
            forecast_time=forecast_time,
            shap_values=shap_values,
            uncertainty_score=confidence_interval[1] - confidence_interval[0] if confidence_interval else None
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def prepare_features(lat, lon):
    """Prepare input features from location"""
    # In production: fetch actual satellite imagery and time-series data
    return {
        'satellite_image': np.random.randn(1, 3, 224, 224),  # Placeholder
        'time_series': np.random.randn(1, 30, 10)  # Placeholder
    }

def calculate_severity(probability, features):
    """Calculate severity score"""
    return probability * 0.9  # Simplified

def get_severity_class(severity_score):
    """Map severity score to class"""
    if severity_score < 0.3:
        return "low"
    elif severity_score < 0.6:
        return "medium"
    elif severity_score < 0.8:
        return "high"
    else:
        return "extreme"

def estimate_magnitude(features):
    """Estimate earthquake magnitude"""
    return np.random.uniform(4.0, 7.0)  # Placeholder

def calculate_affected_radius(severity_score):
    """Calculate affected radius in km"""
    return severity_score * 100.0  # Simplified

@app.get("/health")
async def health():
    return {"status": "healthy", "models_loaded": len(models)}
