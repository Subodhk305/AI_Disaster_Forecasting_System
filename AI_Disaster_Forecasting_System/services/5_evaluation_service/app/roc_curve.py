"""ROC Curve Generation"""
from sklearn.metrics import roc_curve, auc
import numpy as np

def generate_roc_curve(y_true, y_scores):
    """Generate ROC curve data"""
    fpr, tpr, thresholds = roc_curve(y_true, y_scores)
    roc_auc = auc(fpr, tpr)
    
    return {
        "fpr": fpr.tolist(),
        "tpr": tpr.tolist(),
        "auc": float(roc_auc)
    }