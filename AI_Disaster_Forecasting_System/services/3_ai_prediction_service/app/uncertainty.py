"""Uncertainty Estimation using MC Dropout"""
import numpy as np
import torch

def estimate_uncertainty(models, features, n_iterations=100):
    """Estimate prediction uncertainty using Monte Carlo Dropout"""
    predictions = []
    
    for _ in range(n_iterations):
        # Enable dropout during inference
        models['cnn'].train()
        models['lstm'].train()
        
        # Forward pass
        with torch.no_grad():
            cnn_out = models['cnn'](torch.tensor(features['satellite_image'], dtype=torch.float32))
            lstm_out = models['lstm'](torch.tensor(features['time_series'], dtype=torch.float32))
        
        predictions.append(cnn_out.numpy())
    
    # Calculate confidence interval
    predictions = np.array(predictions)
    lower = np.percentile(predictions, 2.5)
    upper = np.percentile(predictions, 97.5)
    
    return lower, upper
