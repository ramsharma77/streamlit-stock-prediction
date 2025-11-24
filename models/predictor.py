"""
Prediction module - makes predictions using loaded SPY models (applied universally)
"""
import pandas as pd
import numpy as np
from typing import Dict
from .feature_engineering import prepare_prediction_features
from .loader import load_all_models
from config import settings
import logging

logger = logging.getLogger(__name__)


def predict_next_candle(df: pd.DataFrame, ticker: str) -> Dict[str, float]:
    """
    Predict the next candle's OHLC values using the SPY-trained models.
    
    Note: This applies SPY models as a universal predictor to any ticker.
    
    Args:
        df: DataFrame with recent stock data (at least look_back rows)
        ticker: Stock ticker for display purposes (actual model is always SPY)
        
    Returns:
        Dictionary with predicted values:
        {
            'Close': predicted_close,
            'High': predicted_high,
            'Low': predicted_low,
            'Open': predicted_open
        }
        
    Raises:
        ValueError: If insufficient data or prediction fails
    """
    if len(df) < settings.LOOK_BACK:
        raise ValueError(f"Need at least {settings.LOOK_BACK} rows of data for prediction")
    
    # Always use SPY models as universal predictor
    base_ticker = settings.BASE_MODEL_TICKER
    logger.info(f"Using {base_ticker} model to predict {ticker}")
    
    # Load SPY models (cached, so only loads once)
    models = load_all_models(base_ticker)
    
    predictions = {}
    
    for target_col in settings.TARGET_COLS:
        try:
            # Prepare features for this target using the input ticker's data
            X_pred = prepare_prediction_features(df, target_col)
            
            # Get SPY model and make prediction
            model = models[target_col]
            predicted_value = model.predict(X_pred)[0]
            
            # Round to 2 decimal places
            predictions[target_col] = round(predicted_value, 2)
            
            logger.debug(f"Predicted {ticker} {target_col}: {predictions[target_col]}")
            
        except Exception as e:
            logger.error(f"Prediction failed for {target_col}: {str(e)}")
            raise ValueError(f"Failed to predict {target_col}: {str(e)}")
    
    # Validation: ensure High >= max(Open, Close) and Low <= min(Open, Close)
    predictions = validate_ohlc_predictions(predictions)
    
    return predictions


def validate_ohlc_predictions(predictions: Dict[str, float]) -> Dict[str, float]:
    """
    Validate and adjust OHLC predictions to ensure logical consistency.
    
    Ensures:
    - High >= max(Open, Close)
    - Low <= min(Open, Close)
    
    Args:
        predictions: Dictionary with OHLC predictions
        
    Returns:
        Adjusted predictions
    """
    open_val = predictions['Open']
    close_val = predictions['Close']
    high_val = predictions['High']
    low_val = predictions['Low']
    
    # Adjust High if needed
    max_oc = max(open_val, close_val)
    if high_val < max_oc:
        logger.warning(f"Adjusting High from {high_val} to {max_oc} (must be >= max(Open, Close))")
        predictions['High'] = max_oc
    
    # Adjust Low if needed
    min_oc = min(open_val, close_val)
    if low_val > min_oc:
        logger.warning(f"Adjusting Low from {low_val} to {min_oc} (must be <= min(Open, Close))")
        predictions['Low'] = min_oc
    
    return predictions


def get_model_metrics() -> Dict[str, Dict[str, float]]:
    """
    Get training metrics for the SPY models.
    
    Returns:
        Dictionary mapping target -> metrics dict
    """
    return settings.MODEL_METRICS.copy()
