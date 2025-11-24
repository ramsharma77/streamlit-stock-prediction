import sys

print("Testing curl_cffi availability:")
try:
    import curl_cffi
    print(f"  curl_cffi: INSTALLED (version {curl_cffi.__version__})")
except ImportError as e:
    print(f"  curl_cffi: NOT INSTALLED ({e})")

print("\nTesting yfinance with curl_cffi:")
try:
    import yfinance as yf
    from datetime import datetime, timedelta

    end_date = datetime.today()
    start_date = end_date - timedelta(days=10)

    ticker_obj = yf.Ticker('SPY')
    df = ticker_obj.history(
        start=start_date.strftime('%Y-%m-%d'),
        end=end_date.strftime('%Y-%m-%d'),
        auto_adjust=False
    )

    print(f"  Fetch result: {'SUCCESS' if not df.empty else 'FAILED (empty dataframe)'}")
    print(f"  Rows fetched: {len(df)}")
    print(f"  Columns: {df.columns.tolist()}")

except Exception as e:
    print(f"  Fetch FAILED: {e}")
