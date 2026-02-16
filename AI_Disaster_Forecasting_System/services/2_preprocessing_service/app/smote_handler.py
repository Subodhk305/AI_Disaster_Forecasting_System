"""
SMOTE for Class Imbalance Handling
As per research paper methodology
"""
from imblearn.over_sampling import SMOTE
import numpy as np

def apply_smote(X, y, sampling_strategy='auto', k_neighbors=5):
    """
    Apply SMOTE to handle class imbalance
    
    Args:
        X: Feature matrix
        y: Labels
        sampling_strategy: SMOTE strategy
        k_neighbors: Number of neighbors for SMOTE
    
    Returns:
        X_resampled, y_resampled
    """
    smote = SMOTE(
        sampling_strategy=sampling_strategy,
        k_neighbors=k_neighbors,
        random_state=42
    )
    
    X_resampled, y_resampled = smote.fit_resample(X, y)
    
    return X_resampled, y_resampled
