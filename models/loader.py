"""
Model loader module - loads pickle models from local storage or GCS
"""
import joblib
import os
from config import settings
import streamlit as st
import logging

logger = logging.getLogger(__name__)

# Only import google.cloud if GCS is enabled
try:
    from google.cloud import storage
    GCS_AVAILABLE = True
except ImportError:
    GCS_AVAILABLE = False
    logger.warning("google-cloud-storage not installed. GCS model loading will not be available.")


@st.cache_resource
def load_model_from_local(ticker: str, target: str):
    """
    Load model from local filesystem.
    
    Args:
        ticker: Stock ticker (e.g., 'SPY')
        target: Target column ('Close', 'High', 'Low', 'Open')
        
    Returns:
        Loaded scikit-learn model
        
    Raises:
        FileNotFoundError: If model file doesn't exist
    """
    model_filename = f'lr_model_{ticker}_{target}.pkl'
    model_path = os.path.join(settings.LOCAL_MODEL_DIR, model_filename)
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    logger.info(f"Loading model from local: {model_path}")
    model = joblib.load(model_path)
    
    return model


@st.cache_resource
def load_model_from_gcs(ticker: str, target: str):
    """
    Load model from Google Cloud Storage.

    Args:
        ticker: Stock ticker (e.g., 'SPY')
        target: Target column ('Close', 'High', 'Low', 'Open')

    Returns:
        Loaded scikit-learn model

    Raises:
        Exception: If GCS download fails
    """
    if not GCS_AVAILABLE:
        raise Exception("google-cloud-storage library not installed. Install with: pip install google-cloud-storage")

    try:
        client = storage.Client(project=settings.GCP_PROJECT_ID)
        bucket = client.bucket(settings.GCS_BUCKET_NAME)
        
        blob_name = f"{settings.GCS_MODEL_PREFIX}lr_model_{ticker}_{target}.pkl"
        blob = bucket.blob(blob_name)
        
        logger.info(f"Loading model from GCS: gs://{settings.GCS_BUCKET_NAME}/{blob_name}")
        
        # Download as bytes and load with joblib
        model_bytes = blob.download_as_bytes()
        model = joblib.loads(model_bytes)
        
        return model
        
    except Exception as e:
        logger.error(f"Failed to load model from GCS: {str(e)}")
        raise


def load_model(ticker: str, target: str):
    """
    Load model from GCS if enabled, otherwise from local filesystem.
    
    Args:
        ticker: Stock ticker (e.g., 'SPY')
        target: Target column ('Close', 'High', 'Low', 'Open')
        
    Returns:
        Loaded scikit-learn model
    """
    try:
        if settings.USE_GCS:
            return load_model_from_gcs(ticker, target)
        else:
            return load_model_from_local(ticker, target)
    except Exception as e:
        logger.warning(f"Primary model loading failed, trying fallback: {str(e)}")
        # Fallback: try local if GCS fails, or vice versa
        try:
            if settings.USE_GCS:
                return load_model_from_local(ticker, target)
            else:
                return load_model_from_gcs(ticker, target)
        except Exception as fallback_error:
            logger.error(f"Both model loading methods failed: {str(fallback_error)}")
            raise Exception(f"Could not load model {ticker}_{target}: {str(e)}")


@st.cache_resource
def load_all_models(ticker: str):
    """
    Load all 4 models for a ticker (Close, High, Low, Open).
    
    Args:
        ticker: Stock ticker
        
    Returns:
        Dictionary mapping target_col -> model
    """
    models = {}
    
    for target in settings.TARGET_COLS:
        try:
            models[target] = load_model(ticker, target)
            logger.info(f"Successfully loaded model for {ticker}_{target}")
        except Exception as e:
            logger.error(f"Failed to load model for {ticker}_{target}: {str(e)}")
            raise
    
    return models
