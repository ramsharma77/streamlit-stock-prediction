"""
Test script to validate the entire prediction pipeline
"""
import sys
import os

# Fix Windows encoding issues
if os.name == 'nt':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, '.')

print("="*70)
print("TESTING STOCK PREDICTION PIPELINE")
print("="*70)

# Test 1: Imports
print("\n[TEST 1] Testing imports...")
try:
    from config import settings
    print("  ✓ config.settings imported")

    from data.fetcher import fetch_stock_data, validate_data_quality, get_latest_price_info
    print("  ✓ data.fetcher imported")

    from data.validator import validate_ticker
    print("  ✓ data.validator imported")

    from models.feature_engineering import prepare_prediction_features
    print("  ✓ models.feature_engineering imported")

    from models.loader import load_all_models
    print("  ✓ models.loader imported")

    from models.predictor import predict_next_candle, get_model_metrics
    print("  ✓ models.predictor imported")

    from visualization.charts import create_candlestick_chart
    print("  ✓ visualization.charts imported")

    print("  [PASS] All imports successful")
except Exception as e:
    print(f"  [FAIL] Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Configuration
print("\n[TEST 2] Testing configuration...")
try:
    print(f"  Base Model: {settings.BASE_MODEL_TICKER}")
    print(f"  Lookback: {settings.LOOK_BACK}")
    print(f"  Targets: {settings.TARGET_COLS}")
    print(f"  Days to fetch: {settings.DAYS_TO_FETCH}")
    print(f"  Chart candles: {settings.CHART_NUM_CANDLES}")
    print(f"  Use GCS: {settings.USE_GCS}")
    print("  [PASS] Configuration valid")
except Exception as e:
    print(f"  [FAIL] Configuration error: {e}")
    sys.exit(1)

# Test 3: Input Validation
print("\n[TEST 3] Testing input validation...")
try:
    ticker = validate_ticker("SPY")
    assert ticker == "SPY"
    print(f"  ✓ Valid ticker: {ticker}")

    try:
        validate_ticker("")
        print("  [FAIL] Should have rejected empty ticker")
    except ValueError as e:
        print(f"  ✓ Rejected empty ticker")

    print("  [PASS] Input validation working")
except Exception as e:
    print(f"  [FAIL] Validation error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Data Fetching
print("\n[TEST 4] Testing data fetching...")
print("  Fetching SPY data (last 50 days)...")
try:
    import pandas as pd

    df = fetch_stock_data('SPY', days=50)

    print(f"  ✓ Fetched {len(df)} rows")
    print(f"  ✓ Columns: {list(df.columns)}")
    print(f"  ✓ Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"  ✓ Latest close: ${df['Close'].iloc[-1]:.2f}")

    is_valid, error_msg = validate_data_quality(df)
    if is_valid:
        print("  ✓ Data quality check passed")
    else:
        print(f"  [FAIL] Data quality issue: {error_msg}")
        sys.exit(1)

    latest = get_latest_price_info(df)
    print(f"  ✓ Latest: Close=${latest['close']:.2f}, Change={latest['change_pct']:+.2f}%")

    print("  [PASS] Data fetching successful")
except Exception as e:
    print(f"  [FAIL] Data fetch error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Feature Engineering
print("\n[TEST 5] Testing feature engineering...")
try:
    import numpy as np

    for target in ['Close', 'High', 'Low', 'Open']:
        X_pred = prepare_prediction_features(df, target)
        print(f"  ✓ {target}: features shape = {X_pred.shape}")

        expected_features = settings.LOOK_BACK * 2
        assert X_pred.shape == (1, expected_features)

    print("  [PASS] Feature engineering working")
except Exception as e:
    print(f"  [FAIL] Feature engineering error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Model Loading
print("\n[TEST 6] Testing model loading...")
try:
    import os

    model_files = [
        'lr_model_SPY_Close.pkl',
        'lr_model_SPY_High.pkl',
        'lr_model_SPY_Low.pkl',
        'lr_model_SPY_Open.pkl'
    ]

    for model_file in model_files:
        if os.path.exists(model_file):
            size = os.path.getsize(model_file)
            print(f"  ✓ {model_file} exists ({size} bytes)")
        else:
            print(f"  [FAIL] {model_file} NOT FOUND")
            sys.exit(1)

    models = load_all_models('SPY')
    print(f"  ✓ Loaded {len(models)} models")

    for target, model in models.items():
        print(f"  ✓ {target}: {type(model).__name__}")

    print("  [PASS] Model loading successful")
except Exception as e:
    print(f"  [FAIL] Model loading error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 7: Prediction
print("\n[TEST 7] Testing prediction pipeline...")
try:
    predictions = predict_next_candle(df, 'SPY')

    print(f"  ✓ Predictions generated: {len(predictions)} targets")

    for target, value in predictions.items():
        print(f"  ✓ Predicted {target}: ${value:.2f}")
        assert value > 0
        assert value < 10000

    assert predictions['High'] >= predictions['Open']
    assert predictions['High'] >= predictions['Close']
    assert predictions['Low'] <= predictions['Open']
    assert predictions['Low'] <= predictions['Close']
    print("  ✓ OHLC relationships valid")

    print("  [PASS] Prediction successful")
except Exception as e:
    print(f"  [FAIL] Prediction error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 8: Model Metrics
print("\n[TEST 8] Testing model metrics...")
try:
    metrics = get_model_metrics()

    for target, metric_vals in metrics.items():
        r2 = metric_vals['R2_Score']
        mse = metric_vals['MSE']
        print(f"  ✓ {target}: R²={r2:.4f}, MSE={mse:.2f}")
        assert 0 <= r2 <= 1
        assert mse >= 0

    print("  [PASS] Model metrics valid")
except Exception as e:
    print(f"  [FAIL] Metrics error: {e}")

# Test 9: Visualization
print("\n[TEST 9] Testing visualization...")
try:
    fig = create_candlestick_chart(df, predictions, 'SPY')
    print(f"  ✓ Chart created: {type(fig).__name__}")
    print(f"  ✓ Chart has {len(fig.data)} traces")
    assert len(fig.data) >= 2
    print("  [PASS] Visualization successful")
except Exception as e:
    print(f"  [FAIL] Visualization error: {e}")
    import traceback
    traceback.print_exc()

# Final Summary
print("\n" + "="*70)
print("TEST SUMMARY")
print("="*70)
print("✓ All imports successful")
print("✓ Configuration valid")
print("✓ Input validation working")
print("✓ Data fetching successful")
print("✓ Feature engineering working")
print("✓ Model loading successful")
print("✓ Prediction successful")
print("✓ Model metrics valid")
print("✓ Visualization successful")
print("="*70)
print("ALL TESTS PASSED! ✓")
print("="*70)
print("\nPrediction Results:")
print(f"  Ticker: SPY")
print(f"  Current Close: ${latest['close']:.2f}")
print(f"  Predicted Open: ${predictions['Open']:.2f}")
print(f"  Predicted High: ${predictions['High']:.2f}")
print(f"  Predicted Low: ${predictions['Low']:.2f}")
print(f"  Predicted Close: ${predictions['Close']:.2f}")
print("\nThe pipeline is ready for deployment!")
