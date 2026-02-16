"""
Feature Fusion Module
Combines CNN and LSTM features
"""
import numpy as np
import torch

def fuse_features(cnn_features, lstm_features, method='concatenate'):
    """
    Fuse features from CNN and LSTM
    
    Args:
        cnn_features: Features from CNN (256-dim)
        lstm_features: Features from LSTM (256-dim)
        method: Fusion method ('concatenate', 'add', 'multiply')
    
    Returns:
        Fused features (512-dim for concatenate)
    """
    if method == 'concatenate':
        return np.concatenate([cnn_features, lstm_features], axis=-1)
    elif method == 'add':
        return cnn_features + lstm_features
    elif method == 'multiply':
        return cnn_features * lstm_features
    else:
        raise ValueError(f"Unknown fusion method: {method}")

def normalize_features(features):
    """L2 normalization"""
    norm = np.linalg.norm(features, axis=-1, keepdims=True)
    return features / (norm + 1e-8)
