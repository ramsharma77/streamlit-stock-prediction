"""
Input validation module
"""
import re
from config import settings


def validate_ticker(ticker: str) -> str:
    """
    Validate ticker symbol for any stock.
    
    Args:
        ticker: Ticker symbol to validate
        
    Returns:
        Validated (uppercase) ticker
        
    Raises:
        ValueError: If ticker is invalid
    """
    if not ticker:
        raise ValueError("Ticker cannot be empty")
    
    ticker = ticker.strip().upper()
    
    # Check length
    if len(ticker) > settings.MAX_TICKER_LENGTH:
        raise ValueError(f"Ticker too long (max {settings.MAX_TICKER_LENGTH} characters)")
    
    # Check blacklist
    if ticker in settings.TICKER_BLACKLIST:
        raise ValueError(f"Invalid ticker: {ticker}")
    
    # Check format: only letters, numbers, dots, hyphens (e.g., BRK.B, BRK-B)
    if not re.match(r'^[A-Z0-9.\-^]+$', ticker):
        raise ValueError("Ticker contains invalid characters (only letters, numbers, '.', '-', '^' allowed)")
    
    return ticker


def validate_num_candles(num_candles: int) -> int:
    """
    Validate number of candles to display.
    
    Args:
        num_candles: Number of candles
        
    Returns:
        Validated number
        
    Raises:
        ValueError: If number is invalid
    """
    if num_candles < settings.LOOK_BACK + 1:
        raise ValueError(f"Number of candles must be at least {settings.LOOK_BACK + 1}")
    
    if num_candles > 100:
        raise ValueError("Number of candles cannot exceed 100")
    
    return num_candles
