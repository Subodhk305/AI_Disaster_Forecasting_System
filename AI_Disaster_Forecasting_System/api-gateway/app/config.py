"""
Configuration management for API Gateway
"""
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "disaster_admin"
    POSTGRES_PASSWORD: str = "disaster_secure_2024"
    POSTGRES_DB: str = "disaster_forecasting"
    
    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # JWT
    JWT_SECRET_KEY: str = "your-super-secret-jwt-key-change-in-production-2024"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    DEBUG: bool = False
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost"]
    
    # Models
    MODEL_PATH: str = "/app/models"
    CNN_MODEL_PATH: str = "/app/models/cnn/resnet50_transfer.pth"
    LSTM_MODEL_PATH: str = "/app/models/lstm/lstm_model.pth"
    XGBOOST_MODEL_PATH: str = "/app/models/xgboost/hybrid_xgb.json"
    
    # Thresholds
    EARTHQUAKE_THRESHOLD: float = 0.75
    FLOOD_THRESHOLD: float = 0.70
    HURRICANE_THRESHOLD: float = 0.80
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
