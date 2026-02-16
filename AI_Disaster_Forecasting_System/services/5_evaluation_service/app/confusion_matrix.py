"""Confusion Matrix Utilities"""
from sklearn.metrics import confusion_matrix
import numpy as np

def generate_confusion_matrix(y_true, y_pred, labels):
    """Generate confusion matrix"""
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    
    return {
        "matrix": cm.tolist(),
        "labels": labels,
        "normalized": (cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]).tolist()
    }