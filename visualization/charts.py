"""
Visualization module - creates interactive Plotly candlestick charts
"""
import plotly.graph_objects as go
import pandas as pd
from datetime import timedelta
from config import settings
import logging

logger = logging.getLogger(__name__)


def create_candlestick_chart(df: pd.DataFrame, predicted_candle: dict, ticker: str) -> go.Figure:
    """
    Create an interactive Plotly candlestick chart with predicted candle.
    
    Args:
        df: DataFrame with historical OHLC data
        predicted_candle: Dictionary with predicted OHLC values
        ticker: Stock ticker symbol
        
    Returns:
        Plotly Figure object
    """
    # Get last N candles
    df_display = df.tail(settings.CHART_NUM_CANDLES).copy()
    
    # Determine next date (skip weekends)
    last_date = df_display['Date'].iloc[-1]
    next_date = last_date + timedelta(days=1)
    while next_date.weekday() >= 5:  # 5=Saturday, 6=Sunday
        next_date += timedelta(days=1)
    
    # Create predicted candle DataFrame
    df_pred = pd.DataFrame({
        'Date': [next_date],
        'Open': [predicted_candle['Open']],
        'High': [predicted_candle['High']],
        'Low': [predicted_candle['Low']],
        'Close': [predicted_candle['Close']],
    })
    
    # Combine historical and predicted
    df_combined = pd.concat([df_display[['Date', 'Open', 'High', 'Low', 'Close']], df_pred], ignore_index=True)
    
    # Create figure
    fig = go.Figure()
    
    # Add historical candles
    fig.add_trace(go.Candlestick(
        x=df_display['Date'],
        open=df_display['Open'],
        high=df_display['High'],
        low=df_display['Low'],
        close=df_display['Close'],
        name='Historical',
        increasing_line_color='green',
        decreasing_line_color='red'
    ))
    
    # Add predicted candle (in black/gray to differentiate)
    fig.add_trace(go.Candlestick(
        x=df_pred['Date'],
        open=df_pred['Open'],
        high=df_pred['High'],
        low=df_pred['Low'],
        close=df_pred['Close'],
        name='Predicted',
        increasing_line_color='blue',
        decreasing_line_color='purple',
        increasing_fillcolor='lightblue',
        decreasing_fillcolor='plum'
    ))
    
    # Update layout
    fig.update_layout(
        title=f'{ticker} - Last {settings.CHART_NUM_CANDLES} Candles + Predicted Next Candle',
        yaxis_title='Price ($)',
        xaxis_title='Date',
        height=settings.CHART_HEIGHT,
        xaxis_rangeslider_visible=False,
        hovermode='x unified',
        template='plotly_white',
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01
        )
    )
    
    # Add annotation for predicted candle
    fig.add_annotation(
        x=next_date,
        y=predicted_candle['High'],
        text="Predicted",
        showarrow=True,
        arrowhead=2,
        arrowsize=1,
        arrowwidth=2,
        arrowcolor="blue",
        ax=0,
        ay=-40
    )
    
    return fig


def create_metrics_table(predictions: dict, latest_prices: dict, metrics: dict) -> pd.DataFrame:
    """
    Create a comparison table of current prices vs predicted prices with metrics.
    
    Args:
        predictions: Dictionary with predicted OHLC values
        latest_prices: Dictionary with latest actual prices
        metrics: Dictionary with model performance metrics
        
    Returns:
        DataFrame with comparison data
    """
    data = []
    
    for target in ['Open', 'High', 'Low', 'Close']:
        current = latest_prices.get(target.lower(), 0)
        predicted = predictions[target]
        change = predicted - current
        change_pct = (change / current * 100) if current != 0 else 0
        
        data.append({
            'Metric': target,
            'Current': f"${current:.2f}",
            'Predicted': f"${predicted:.2f}",
            'Change': f"${change:+.2f}",
            'Change %': f"{change_pct:+.2f}%",
            'Model R²': f"{metrics.get(target, {}).get('R2_Score', 0):.4f}"
        })
    
    return pd.DataFrame(data)
