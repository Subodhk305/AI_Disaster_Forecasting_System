"""Train XGBoost classifier"""
import xgboost as xgb

def train_xgboost_model(X_train, y_train, X_val, y_val):
    """Train XGBoost on fused features"""
    model = xgb.XGBClassifier(
        max_depth=10,
        learning_rate=0.1,
        n_estimators=200,
        objective='multi:softprob',
        num_class=4,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42
    )
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        early_stopping_rounds=20,
        verbose=True
    )
    
    return model