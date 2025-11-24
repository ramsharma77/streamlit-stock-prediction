"""
Main Streamlit Application - Universal Stock Price Prediction
Uses SPY-trained models to predict any ticker
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings
from data import fetch_stock_data, validate_data_quality, get_latest_price_info, validate_ticker
from models import predict_next_candle, get_model_metrics
from visualization import create_candlestick_chart, create_metrics_table
from utils import setup_logger

# Setup logging
logger = setup_logger()

# Page configuration
st.set_page_config(
    page_title=settings.APP_TITLE,
    page_icon=settings.APP_ICON,
    layout=settings.PAGE_LAYOUT
)

# Custom CSS
st.markdown("""
<style>
.big-font {
    font-size:20px !important;
    font-weight: bold;
}
.success-box {
    padding: 20px;
    border-radius: 5px;
    background-color: #d4edda;
    border: 1px solid #c3e6cb;
    margin: 10px 0;
}
.info-box {
    padding: 15px;
    border-radius: 5px;
    background-color: #d1ecf1;
    border: 1px solid #bee5eb;
    margin: 10px 0;
}
</style>
""", unsafe_allow_html=True)

# Header
st.title(f"{settings.APP_ICON} {settings.APP_TITLE}")
st.markdown(f"*{settings.APP_SUBTITLE}*")
st.markdown("---")

# Initialize session state for prediction history
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []

# Sidebar - Model Information
with st.sidebar:
    st.header("ℹ️ Model Information")
    st.write(f"**Base Model:** {settings.BASE_MODEL_TICKER}")
    st.write(f"**Lookback Period:** {settings.LOOK_BACK} days")
    st.write(f"**Targets:** {', '.join(settings.TARGET_COLS)}")
    
    st.markdown("---")
    st.header("📊 Model Performance (on SPY)")
    metrics = get_model_metrics()
    for target, metric_values in metrics.items():
        st.metric(
            label=target,
            value=f"R² = {metric_values['R2_Score']:.4f}",
            delta=f"MSE: {metric_values['MSE']:.2f}"
        )
    
    st.markdown("---")
    st.header("📝 Instructions")
    st.write("""
    1. Enter any stock ticker (e.g., AAPL, TSLA, QQQ)
    2. Click 'Predict' to generate forecast
    3. View 30 historical + 1 predicted candle
    4. Enter another ticker to continue
    """)
    
    st.markdown("---")
    st.caption(f"Data cached for {settings.YFINANCE_CACHE_TTL}s | Chart shows {settings.CHART_NUM_CANDLES} candles")

# Main input section
st.header("🎯 Enter Ticker to Predict")

col1, col2 = st.columns([3, 1])

with col1:
    ticker_input = st.text_input(
        "Stock Ticker Symbol",
        placeholder="Enter ticker (e.g., AAPL, TSLA, NVDA, QQQ)",
        help="Enter any valid stock ticker symbol. The SPY-trained model will be applied universally.",
        key="ticker_input"
    )

with col2:
    st.write("")  # Spacing
    st.write("")  # Spacing
    predict_button = st.button("🔮 Predict", type="primary", use_container_width=True)

# Process prediction
if predict_button:
    if not ticker_input or ticker_input.strip().upper() == 'EXIT':
        st.info("👋 Enter a ticker symbol to get started, or close the browser to exit.")
    else:
        try:
            # Validate ticker
            ticker = validate_ticker(ticker_input)
            
            with st.spinner(f"📥 Fetching data for {ticker}..."):
                # Fetch data
                df = fetch_stock_data(ticker, days=settings.DAYS_TO_FETCH)
                
                # Validate data quality
                is_valid, error_msg = validate_data_quality(df)
                if not is_valid:
                    st.error(f"❌ Data quality issue: {error_msg}")
                    st.stop()
                
                logger.info(f"Successfully fetched {len(df)} days of data for {ticker}")
            
            with st.spinner(f"🤖 Generating predictions using {settings.BASE_MODEL_TICKER} model..."):
                # Make prediction
                predictions = predict_next_candle(df, ticker)
                
                # Get latest price info
                latest_info = get_latest_price_info(df)
                
                logger.info(f"Prediction completed for {ticker}: {predictions}")
            
            # Success message
            st.markdown(f"""
            <div class="success-box">
                <h3>✅ Prediction Complete for {ticker}</h3>
                <p><strong>Latest Close:</strong> ${latest_info['close']:.2f} ({latest_info['change_pct']:+.2f}%)</p>
                <p><strong>Prediction Date:</strong> Next Trading Day</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Display predictions in columns
            st.subheader("📈 Predicted Next Candle")
            pred_cols = st.columns(4)
            
            colors = {
                'Open': 'blue',
                'High': 'green',
                'Low': 'red',
                'Close': 'orange'
            }
            
            for idx, (target, value) in enumerate(predictions.items()):
                with pred_cols[idx]:
                    current = latest_info[target.lower()]
                    change = value - current
                    change_pct = (change / current * 100) if current != 0 else 0
                    
                    st.metric(
                        label=target,
                        value=f"${value:.2f}",
                        delta=f"{change:+.2f} ({change_pct:+.2f}%)"
                    )
            
            # Metrics comparison table
            st.subheader("📊 Detailed Comparison")
            metrics_df = create_metrics_table(predictions, latest_info, get_model_metrics())
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)
            
            # Candlestick chart
            st.subheader(f"🕯️ Candlestick Chart - {ticker}")
            fig = create_candlestick_chart(df, predictions, ticker)
            st.plotly_chart(fig, use_container_width=True)
            
            # Add to history
            st.session_state.prediction_history.append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'ticker': ticker,
                'predictions': predictions,
                'latest_close': latest_info['close']
            })
            
            st.markdown("---")
            st.info("💡 Enter another ticker above to generate more predictions!")
            
        except ValueError as e:
            st.error(f"❌ Validation Error: {str(e)}")
            logger.error(f"Validation error for {ticker_input}: {str(e)}")
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            logger.error(f"Error processing {ticker_input}: {str(e)}", exc_info=True)

# Prediction History
if st.session_state.prediction_history:
    st.markdown("---")
    st.header("📜 Prediction History")
    
    history_df = pd.DataFrame(st.session_state.prediction_history)
    
    # Format predictions for display
    for idx, row in history_df.iterrows():
        with st.expander(f"🔹 {row['ticker']} - {row['timestamp']}"):
            cols = st.columns(5)
            cols[0].write(f"**Latest Close:** ${row['latest_close']:.2f}")
            for i, (target, value) in enumerate(row['predictions'].items(), 1):
                cols[i].write(f"**{target}:** ${value:.2f}")
    
    if st.button("🗑️ Clear History"):
        st.session_state.prediction_history = []
        st.rerun()

# Footer
st.markdown("---")
st.caption(f"Powered by SPY-trained LinearRegression models | Built with Streamlit | {datetime.now().year}")
