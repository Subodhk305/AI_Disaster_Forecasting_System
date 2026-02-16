"""
Feature Scaling Module
"""
from sklearn.preprocessing import StandardScaler
import joblib
import os

scaler = StandardScaler()

def scale_features(features, fit=False):
    """Scale features using StandardScaler"""
    if fit:
        scaled = scaler.fit_transform(features)
        # Save scaler
        joblib.dump(scaler, "/app/models/scalers/standard_scaler.pkl")
    else:
        # Load scaler
        if os.path.exists("/app/models/scalers/standard_scaler.pkl"):
            scaler = joblib.load("/app/models/scalers/standard_scaler.pkl")
        scaled = scaler.transform(features)
    
    return scaled
