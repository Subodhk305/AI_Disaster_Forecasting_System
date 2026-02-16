"""Model Evaluation"""
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, classification_report
import numpy as np

def evaluate_model(model, X_test, y_test):
    """Evaluate model performance"""
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)
    
    metrics = {
        "precision": precision_score(y_test, y_pred, average='weighted'),
        "recall": recall_score(y_test, y_pred, average='weighted'),
        "f1_score": f1_score(y_test, y_pred, average='weighted'),
        "roc_auc": roc_auc_score(y_test, y_pred_proba, multi_class='ovr', average='weighted')
    }
    
    print("
Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Earthquake', 'Flood', 'Hurricane', 'Wildfire']))
    
    return metrics