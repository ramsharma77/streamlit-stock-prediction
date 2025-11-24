"""
Data fetching module using yfinance with Streamlit caching
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import streamlit as st
from config import settings
import logging
import time

logger = logging.getLogger(__name__)


@st.cache_data(ttl=settings.YFINANCE_CACHE_TTL, max_entries=settings.MAX_CACHE_ENTRIES)
def fetch_stock_data(ticker: str, days: int = settings.DAYS_TO_FETCH) -> pd.DataFrame:
    """
    Fetch historical stock data from yfinance with caching.

    Args:
        ticker: Stock ticker symbol (e.g., 'SPY')
        days: Number of days to fetch (default: 30)

    Returns:
        DataFrame with columns: Date, Close, High, Low, Open, Volume

    Raises:
        ValueError: If data fetch fails or insufficient data returned
    """
    try:
        # Calculate date range
        end_date = datetime.today()
        start_date = end_date - timedelta(days=days * 2)  # Fetch extra to ensure enough trading days

        logger.info(f"Fetching {ticker} data from {start_date.date()} to {end_date.date()}")

        # Use Ticker object approach with retry logic
        # yfinance now handles sessions internally with curl_cffi
        max_retries = 3
        stock_data = None

        for attempt in range(max_retries):
            try:
                ticker_obj = yf.Ticker(ticker)
                stock_data = ticker_obj.history(
                    start=start_date.strftime('%Y-%m-%d'),
                    end=end_date.strftime('%Y-%m-%d'),
                    auto_adjust=False
                )
                if not stock_data.empty:
                    logger.info(f"Successfully fetched data on attempt {attempt + 1}")
                    break
                logger.warning(f"Attempt {attempt + 1}/{max_retries}: No data returned")
                time.sleep(2)  # Wait before retry
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(3)  # Wait longer between retries
                else:
                    raise

        if stock_data is None or stock_data.empty:
            raise ValueError(f"No data returned for ticker {ticker} after {max_retries} attempts")

        # Flatten multi-level columns if present
        if isinstance(stock_data.columns, pd.MultiIndex):
            stock_data.columns = stock_data.columns.get_level_values(0)

        # Reset index to make Date a column
        stock_data = stock_data.reset_index()

        # Clean column names (Ticker.history uses different naming)
        stock_data.columns = [col.strip() for col in stock_data.columns]

        # Ensure we have the required columns
        required_cols = ['Date', 'Close', 'High', 'Low', 'Open', 'Volume']
        missing_cols = [col for col in required_cols if col not in stock_data.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")

        # Drop unnecessary columns
        cols_to_drop = [col for col in stock_data.columns if col not in required_cols]
        if cols_to_drop:
            stock_data = stock_data.drop(columns=cols_to_drop)

        # Keep only the required number of trading days
        stock_data = stock_data.tail(days)

        # Reorder columns
        stock_data = stock_data[required_cols]
        
        # Round prices to 2 decimal places
        price_columns = ['Close', 'High', 'Low', 'Open']
        stock_data[price_columns] = stock_data[price_columns].round(2)
        
        logger.info(f"Successfully fetched {len(stock_data)} trading days for {ticker}")
        
        # Validate minimum rows
        if len(stock_data) < settings.LOOK_BACK + 1:
            raise ValueError(
                f"Insufficient data: need at least {settings.LOOK_BACK + 1} days, got {len(stock_data)}"
            )
        
        return stock_data
        
    except Exception as e:
        logger.error(f"Error fetching data for {ticker}: {str(e)}")
        raise ValueError(f"Failed to fetch stock data: {str(e)}")


def validate_data_quality(df: pd.DataFrame) -> tuple[bool, str]:
    """
    Validate the quality of fetched stock data.
    
    Args:
        df: DataFrame with stock data
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check for missing values
    if df.isnull().any().any():
        missing_cols = df.columns[df.isnull().any()].tolist()
        return False, f"Missing values found in columns: {missing_cols}"
    
    # Check for invalid prices (negative or zero)
    price_cols = ['Close', 'High', 'Low', 'Open']
    for col in price_cols:
        if (df[col] <= 0).any():
            return False, f"Invalid prices found in column {col} (negative or zero)"
    
    # Check OHLC relationships
    invalid_ohlc = (
        (df['High'] < df['Low']) | 
        (df['High'] < df['Open']) | 
        (df['High'] < df['Close']) |
        (df['Low'] > df['Open']) | 
        (df['Low'] > df['Close'])
    )
    
    if invalid_ohlc.any():
        return False, "Invalid OHLC relationships found (High < Low or out-of-range Open/Close)"
    
    return True, ""


def get_latest_price_info(df: pd.DataFrame) -> dict:
    """
    Get latest price information from the DataFrame.
    
    Args:
        df: DataFrame with stock data
        
    Returns:
        Dictionary with latest price information
    """
    latest = df.iloc[-1]
    
    return {
        'date': latest['Date'],
        'close': latest['Close'],
        'open': latest['Open'],
        'high': latest['High'],
        'low': latest['Low'],
        'volume': int(latest['Volume']),
        'change': latest['Close'] - latest['Open'],
        'change_pct': ((latest['Close'] - latest['Open']) / latest['Open']) * 100
    }
