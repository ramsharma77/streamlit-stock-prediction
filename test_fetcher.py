"""
Test script to verify data fetcher is working correctly
"""
import sys
import os
if os.name == 'nt':  # Windows encoding fix
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from data.fetcher import fetch_stock_data, validate_data_quality, get_latest_price_info
from config import settings
import pandas as pd

print("=" * 70)
print("TESTING DATA FETCHER")
print("=" * 70)

# Test 1: Fetch SPY data
print("\n[TEST 1] Fetching SPY data (50 days)...")
try:
    df = fetch_stock_data('SPY', days=50)
    print(f"  ✓ Data fetched successfully")
    print(f"  ✓ Rows fetched: {len(df)}")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

# Test 2: Check DataFrame structure
print("\n[TEST 2] Checking DataFrame structure...")
print(f"  Shape: {df.shape}")
print(f"  Columns: {df.columns.tolist()}")
print(f"  Expected: ['Date', 'Close', 'High', 'Low', 'Open', 'Volume']")

required_cols = ['Date', 'Close', 'High', 'Low', 'Open', 'Volume']
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    print(f"  ✗ FAILED: Missing columns: {missing_cols}")
    sys.exit(1)
else:
    print(f"  ✓ All required columns present")

# Test 3: Check data types
print("\n[TEST 3] Checking data types...")
print(f"  Date dtype: {df['Date'].dtype}")
print(f"  Close dtype: {df['Close'].dtype}")
print(f"  High dtype: {df['High'].dtype}")
print(f"  Low dtype: {df['Low'].dtype}")
print(f"  Open dtype: {df['Open'].dtype}")
print(f"  Volume dtype: {df['Volume'].dtype}")

# Test 4: Display sample data
print("\n[TEST 4] Sample data (first 3 rows)...")
print(df.head(3).to_string())

print("\n[TEST 5] Sample data (last 3 rows)...")
print(df.tail(3).to_string())

# Test 5: Check for required minimum rows
print(f"\n[TEST 6] Checking minimum rows requirement...")
min_required = settings.LOOK_BACK + 1  # Need at least 10 rows (9 lookback + 1)
print(f"  Required minimum: {min_required} rows")
print(f"  Actual rows: {len(df)}")
if len(df) >= min_required:
    print(f"  ✓ Sufficient data for prediction")
else:
    print(f"  ✗ FAILED: Insufficient data")
    sys.exit(1)

# Test 6: Validate data quality
print("\n[TEST 7] Validating data quality...")
is_valid, error_msg = validate_data_quality(df)
if is_valid:
    print(f"  ✓ Data quality check passed")
else:
    print(f"  ✗ FAILED: {error_msg}")
    sys.exit(1)

# Test 7: Check OHLC relationships
print("\n[TEST 8] Checking OHLC relationships...")
ohlc_valid = (
    (df['High'] >= df['Low']).all() and
    (df['High'] >= df['Open']).all() and
    (df['High'] >= df['Close']).all() and
    (df['Low'] <= df['Open']).all() and
    (df['Low'] <= df['Close']).all()
)
if ohlc_valid:
    print(f"  ✓ All OHLC relationships valid")
else:
    print(f"  ✗ FAILED: Invalid OHLC relationships")
    sys.exit(1)

# Test 8: Get latest price info
print("\n[TEST 9] Getting latest price info...")
try:
    latest_info = get_latest_price_info(df)
    print(f"  Date: {latest_info['date']}")
    print(f"  Open: ${latest_info['open']:.2f}")
    print(f"  High: ${latest_info['high']:.2f}")
    print(f"  Low: ${latest_info['low']:.2f}")
    print(f"  Close: ${latest_info['close']:.2f}")
    print(f"  Volume: {latest_info['volume']:,}")
    print(f"  Change: ${latest_info['change']:.2f} ({latest_info['change_pct']:+.2f}%)")
    print(f"  ✓ Latest price info retrieved successfully")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

# Test 9: Check if data can be used for feature engineering
print("\n[TEST 10] Checking compatibility with feature engineering...")
try:
    # Simulate what feature engineering does
    last_9_rows = df.tail(settings.LOOK_BACK)
    if len(last_9_rows) == settings.LOOK_BACK:
        print(f"  ✓ Can extract {settings.LOOK_BACK} lagged features")

        # Check if we can create lagged features
        lagged_prices = last_9_rows['Close'].values[::-1]  # Reverse order
        lagged_volumes = last_9_rows['Volume'].values[::-1]

        print(f"  ✓ Lagged prices shape: {lagged_prices.shape}")
        print(f"  ✓ Lagged volumes shape: {lagged_volumes.shape}")
        print(f"  ✓ Total features: {len(lagged_prices) + len(lagged_volumes)}")
    else:
        print(f"  ✗ FAILED: Cannot extract {settings.LOOK_BACK} rows")
        sys.exit(1)
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

# Test 10: Test with another ticker
print("\n[TEST 11] Testing with another ticker (AAPL)...")
try:
    df_aapl = fetch_stock_data('AAPL', days=50)
    print(f"  ✓ AAPL data fetched: {len(df_aapl)} rows")
    print(f"  ✓ Latest AAPL close: ${df_aapl['Close'].iloc[-1]:.2f}")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("ALL FETCHER TESTS PASSED! ✓")
print("=" * 70)
print("\nSummary:")
print(f"  • Data fetching: WORKING")
print(f"  • DataFrame structure: CORRECT")
print(f"  • Data quality: VALID")
print(f"  • OHLC relationships: VALID")
print(f"  • Feature engineering compatible: YES")
print(f"  • Multiple tickers: WORKING")
print("\nThe fetcher is ready for deployment!")
