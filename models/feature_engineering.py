"""
Feature engineering module - creates lagged features for prediction
Extracted from next_candle.ipynb
"""
import pandas as pd
import numpy as np
from config import settings
import logging

logger = logging.getLogger(__name__)


def create_lagged_features(df: pd.DataFrame, target_col: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Generate lagged features for a single target column.
    
    This function creates features using the last N days of:
    - Target column values (Close/High/Low/Open)
    - Volume values
    
    Args:
        df: DataFrame with columns [Date, Close, High, Low, Open, Volume]
        target_col: Target column name ('Close', 'High', 'Low', or 'Open')
        
    Returns:
        Tuple of (X_features, y_target) DataFrames
        
    Example:
        For Close prediction with look_back=9:
        Features: Close_lag_1 through Close_lag_9, Volume_lag_1 through Volume_lag_9 (18 total)
        Target: next_Close (the value to predict)
    """
    df = df.sort_values('Date').reset_index(drop=True).copy()
    look_back = settings.LOOK_BACK
    
    # Create target (next day's value)
    df['next_' + target_col] = df[target_col].shift(-1)
    
    # Create lagged features for target column
    for i in range(1, look_back + 1):
        df[f'{target_col}_lag_{i}'] = df[target_col].shift(i)
    
    # Create lagged features for Volume
    for i in range(1, look_back + 1):
        df[f'Volume_lag_{i}'] = df['Volume'].shift(i)
    
    # Drop rows with NaN (first 'look_back' rows and last row)
    df = df.dropna()
    
    # Prepare feature columns
    X_cols = [f'{target_col}_lag_{i}' for i in range(1, look_back + 1)] + \
             [f'Volume_lag_{i}' for i in range(1, look_back + 1)]
    
    X = df[X_cols]
    y = df['next_' + target_col]
    
    logger.info(f"Created {len(X_cols)} lagged features for {target_col}: {len(X)} samples")
    
    return X, y


def prepare_prediction_features(df: pd.DataFrame, target_col: str) -> np.ndarray:
    """
    Prepare features for making a prediction on the most recent data.
    
    Args:
        df: DataFrame with recent stock data (at least look_back rows)
        target_col: Target column to predict
        
    Returns:
        NumPy array of shape (1, 18) ready for model.predict()
    """
    look_back = settings.LOOK_BACK
    
    # Ensure we have enough data
    if len(df) < look_back:
        raise ValueError(f"Need at least {look_back} rows of data, got {len(df)}")
    
    # Get the most recent look_back rows
    recent_data = df.tail(look_back).copy()
    
    # Build feature vector: [target_lag_1, ..., target_lag_9, volume_lag_1, ..., volume_lag_9]
    features = []
    
    # Add lagged target values (most recent first: lag_1 is yesterday, lag_9 is 9 days ago)
    for i in range(look_back):
        features.append(recent_data[target_col].iloc[-(i+1)])
    
    # Add lagged volume values
    for i in range(look_back):
        features.append(recent_data['Volume'].iloc[-(i+1)])
    
    # Reshape to (1, 18) for sklearn predict
    X_pred = np.array(features).reshape(1, -1)
    
    logger.debug(f"Prepared prediction features for {target_col}: shape {X_pred.shape}")
    
    return X_pred
