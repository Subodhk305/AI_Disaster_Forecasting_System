"""Load pre-trained hybrid model"""
import torch
import xgboost as xgb
import os

def load_hybrid_model():
    """Load CNN, LSTM, and XGBoost models"""
    models = {}
    
    # Load CNN (ResNet-50)
    if os.path.exists("/app/models/cnn/resnet50_transfer.pth"):
        from hybrid_model.cnn_resnet50 import create_cnn_model
        models['cnn'] = create_cnn_model()
        models['cnn'].load_state_dict(torch.load("/app/models/cnn/resnet50_transfer.pth"))
        models['cnn'].eval()
    
    # Load LSTM
    if os.path.exists("/app/models/lstm/lstm_model.pth"):
        from hybrid_model.lstm_model import create_lstm_model
        models['lstm'] = create_lstm_model()
        models['lstm'].load_state_dict(torch.load("/app/models/lstm/lstm_model.pth"))
        models['lstm'].eval()
    
    # Load XGBoost
    if os.path.exists("/app/models/xgboost/hybrid_xgb.json"):
        models['xgboost'] = xgb.Booster()
        models['xgboost'].load_model("/app/models/xgboost/hybrid_xgb.json")
    
    return models
