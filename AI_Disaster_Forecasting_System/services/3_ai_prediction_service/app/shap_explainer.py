"""SHAP Explainability Module"""
import shap
import numpy as np

def get_shap_explanation(model, features):
    """Generate SHAP values for prediction explanation"""
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(features)
    
    # Convert to dict format
    explanation = {
        "shap_values": shap_values.tolist() if hasattr(shap_values, 'tolist') else shap_values,
        "base_value": float(explainer.expected_value),
        "feature_names": [f"feature_{i}" for i in range(len(features))]
    }
    
    return explanation
