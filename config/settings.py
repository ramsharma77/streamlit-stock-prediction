"""
Configuration settings for the Stock Prediction Streamlit App
"""
import os
from typing import List

# Application Settings
APP_TITLE = "Universal Stock Price Prediction"
APP_SUBTITLE = "Using SPY-trained model as universal predictor for all tickers"
APP_ICON = "📈"
PAGE_LAYOUT = "wide"

# Model Configuration
BASE_MODEL_TICKER = "SPY"  # Models trained on SPY data, applied universally
TARGET_COLS: List[str] = ['Close', 'High', 'Low', 'Open']
LOOK_BACK = 9  # Number of lagged days for features

# Model Metrics (from SPY training)
MODEL_METRICS = {
    'Close': {'MSE': 49.2859, 'R2_Score': 0.9944},
    'High': {'MSE': 35.1783, 'R2_Score': 0.9960},
    'Low': {'MSE': 47.6545, 'R2_Score': 0.9946},
    'Open': {'MSE': 45.9085, 'R2_Score': 0.9948},
}

# Data Fetching Settings
DAYS_TO_FETCH = 50  # Fetch 50 trading days (display last 30 + have buffer for lookback)
YFINANCE_CACHE_TTL = 3600  # Cache yfinance data for 1 hour (3600 seconds)
MAX_CACHE_ENTRIES = 100  # Maximum number of cached data entries

# GCP Settings (from environment variables)
GCP_PROJECT_ID = os.getenv('GCP_PROJECT_ID', '')
GCS_BUCKET_NAME = os.getenv('GCS_BUCKET_NAME', 'stock-prediction-models')
GCS_MODEL_PREFIX = os.getenv('GCS_MODEL_PREFIX', 'models/v1.0.0/')
USE_GCS = os.getenv('USE_GCS', 'False').lower() == 'true'

# Local Model Path (fallback when GCS is not used)
# Points to the app root directory where .pkl files are located
LOCAL_MODEL_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

# Authentication Settings
AUTH_ENABLED = os.getenv('AUTH_ENABLED', 'False').lower() == 'true'
AUTHORIZED_EMAILS = os.getenv('AUTHORIZED_EMAILS', '').split(',')

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Visualization Settings
CHART_NUM_CANDLES = 30  # Number of historical candles to show
CHART_TOTAL_CANDLES = CHART_NUM_CANDLES + 1  # 30 historical + 1 predicted
# Dynamic height: ~20px per candle for optimal spacing
CHART_HEIGHT = max(600, CHART_TOTAL_CANDLES * 18)  # Minimum 600px, scales with candle count
CHART_WIDTH = None  # None = use Streamlit container width (responsive)

# Rate Limiting
MAX_REQUESTS_PER_HOUR = 60  # Per user

# Ticker Validation
TICKER_BLACKLIST = ['', 'TEST', 'NULL']  # Invalid tickers
MAX_TICKER_LENGTH = 10  # Maximum length for ticker symbol
