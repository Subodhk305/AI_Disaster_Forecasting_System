"""
Complete Hybrid Model Training Pipeline
CNN (ResNet-50) + LSTM + XGBoost

Run this to train the complete model following research paper methodology
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
import joblib
import logging

from dataset_loader import DisasterDataset
from train_cnn_only import train_cnn
from train_lstm_only import train_lstm
from train_xgboost import train_xgboost_model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def train_hybrid_model(data_path="../data", epochs_cnn=50, epochs_lstm=50):
    """
    Train complete hybrid model
    
    Steps:
    1. Load and preprocess data
    2. Train CNN (ResNet-50) on satellite imagery
    3. Train LSTM on time-series sequences
    4. Extract features from both models
    5. Train XGBoost on fused features
    """
    
    logger.info("="*80)
    logger.info("HYBRID MODEL TRAINING - RESEARCH PAPER IMPLEMENTATION")
    logger.info("="*80)
    
    # Step 1: Load dataset
    logger.info("
[1/5] Loading dataset...")
    dataset = DisasterDataset(data_path)
    train_loader, val_loader, test_loader = dataset.get_dataloaders()
    
    # Step 2: Train CNN
    logger.info("
[2/5] Training CNN (ResNet-50)...")
    cnn_model = train_cnn(train_loader, val_loader, epochs=epochs_cnn)
    torch.save(cnn_model.state_dict(), "../models/cnn/resnet50_transfer.pth")
    logger.info("✓ CNN model saved")
    
    # Step 3: Train LSTM
    logger.info("
[3/5] Training LSTM...")
    lstm_model = train_lstm(train_loader, val_loader, epochs=epochs_lstm)
    torch.save(lstm_model.state_dict(), "../models/lstm/lstm_model.pth")
    logger.info("✓ LSTM model saved")
    
    # Step 4: Extract features
    logger.info("
[4/5] Extracting features for XGBoost...")
    X_train, y_train = extract_features(cnn_model, lstm_model, train_loader)
    X_val, y_val = extract_features(cnn_model, lstm_model, val_loader)
    X_test, y_test = extract_features(cnn_model, lstm_model, test_loader)
    
    # Step 5: Train XGBoost
    logger.info("
[5/5] Training XGBoost classifier...")
    xgb_model = train_xgboost_model(X_train, y_train, X_val, y_val)
    xgb_model.save_model("../models/xgboost/hybrid_xgb.json")
    logger.info("✓ XGBoost model saved")
    
    # Evaluate
    logger.info("
" + "="*80)
    logger.info("EVALUATION ON TEST SET")
    logger.info("="*80)
    
    from evaluation import evaluate_model
    metrics = evaluate_model(xgb_model, X_test, y_test)
    
    logger.info(f"
F1-Score: {metrics['f1_score']:.4f} (Expected: ≥0.87)")
    logger.info(f"ROC-AUC: {metrics['roc_auc']:.4f} (Expected: ≥0.93)")
    logger.info(f"Precision: {metrics['precision']:.4f}")
    logger.info(f"Recall: {metrics['recall']:.4f}")
    
    logger.info("
✅ Training complete!")
    
    return cnn_model, lstm_model, xgb_model, metrics

def extract_features(cnn_model, lstm_model, dataloader):
    """Extract fused features"""
    cnn_model.eval()
    lstm_model.eval()
    
    features = []
    labels = []
    
    with torch.no_grad():
        for batch in dataloader:
            satellite_imgs, time_series, y = batch
            
            # CNN features
            cnn_feat = cnn_model(satellite_imgs).cpu().numpy()
            
            # LSTM features
            lstm_feat = lstm_model(time_series).cpu().numpy()
            
            # Concatenate
            fused = np.concatenate([cnn_feat, lstm_feat], axis=1)
            
            features.append(fused)
            labels.append(y.numpy())
    
    X = np.vstack(features)
    y = np.concatenate(labels)
    
    return X, y

if __name__ == "__main__":
    train_hybrid_model()