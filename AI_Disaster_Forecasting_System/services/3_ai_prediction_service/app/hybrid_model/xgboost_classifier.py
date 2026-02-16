"""
XGBoost Final Classifier
Takes fused features and predicts disaster type, probability, severity
"""
import xgboost as xgb
import numpy as np

def create_xgboost_model():
    """Create XGBoost classifier"""
    params = {
        'max_depth': 10,
        'learning_rate': 0.1,
        'n_estimators': 200,
        'objective': 'multi:softprob',
        'num_class': 4,  # earthquake, flood, hurricane, wildfire
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'reg_alpha': 0.1,
        'reg_lambda': 1.0,
        'random_state': 42
    }
    
    model = xgb.XGBClassifier(**params)
    return model

def train_xgboost(X_train, y_train, X_val, y_val):
    """Train XGBoost model"""
    model = create_xgboost_model()
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        early_stopping_rounds=20,
        verbose=True
    )
    
    return model
