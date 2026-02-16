"""
Model Evaluation Metrics Service
"""
from fastapi import FastAPI
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
import numpy as np

app = FastAPI(title="Evaluation Service")

@app.post("/calculate_metrics")
async def calculate_metrics(y_true: list, y_pred: list, y_pred_proba: list = None):
    """Calculate evaluation metrics"""
    metrics = {
        "precision": float(precision_score(y_true, y_pred, average='weighted')),
        "recall": float(recall_score(y_true, y_pred, average='weighted')),
        "f1_score": float(f1_score(y_true, y_pred, average='weighted')),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist()
    }
    
    if y_pred_proba:
        metrics["roc_auc"] = float(roc_auc_score(y_true, y_pred_proba, multi_class='ovr'))
    
    return metrics

@app.get("/compare")
async def compare_models():
    """Compare model architectures (from paper)"""
    return {
        "models": [
            {"name": "Logistic Regression", "f1": 0.70, "roc_auc": 0.78},
            {"name": "Random Forest", "f1": 0.77, "roc_auc": 0.85},
            {"name": "CNN Only", "f1": 0.81, "roc_auc": 0.88},
            {"name": "LSTM Only", "f1": 0.80, "roc_auc": 0.87},
            {"name": "Hybrid (CNN+LSTM+XGBoost)", "f1": 0.87, "roc_auc": 0.93}
        ]
    }