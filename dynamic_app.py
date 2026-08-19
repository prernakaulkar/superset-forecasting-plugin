import pandas as pd
from prophet import Prophet
import plotly.graph_objects as go
from genai_summary import get_forecast_summary
import os

def run_forecast(filepath, date_column, value_column, periods=90):
    
    # Step 1 - Load any CSV
    print(f"Loading data from: {filepath}")
    df = pd.read_csv(filepath)
    
    # Step 2 - Validate columns exist
    if date_column not in df.columns:
        raise ValueError(f"Column '{date_column}' not found! Available: {list(df.columns)}")
    if value_column not in df.columns:
        raise ValueError(f"Column '{value_column}' not found! Available: {list(df.columns)}")
    
    # Step 3 - Prepare for Prophet
    df[date_column] = pd.to_datetime(df[date_column], dayfirst=True)
    df = df.groupby(date_column)[value_column].sum().reset_index()
    df.columns = ['ds', 'y']
    print(f"Data ready: {len(df)} rows")
    
    # Step 4 - Train Prophet
    model = Prophet(yearly_seasonality=True, weekly_seasonality=True)
    model.fit(df)
    
    # Step 5 - Forecast
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    forecast_only = forecast.tail(periods)
    
    # Step 6 - Get summary
    summary = get_forecast_summary(forecast_only)
    print(f"\n{summary}")
    
    # Step 7 - Plot
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['ds'], y=df['y'],
        name=f'Historical {value_column}',
        line=dict(color='royalblue', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast['ds'], y=forecast['yhat'],
        name='Forecast',
        line=dict(color='orange', width=2, dash='dash')
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast['ds'], y=forecast['yhat_upper'],
        fill=None, line=dict(color='lightgrey'), showlegend=False
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast['ds'], y=forecast['yhat_lower'],
        fill='tonexty', line=dict(color='lightgrey'),
        name='Confidence Interval'
    ))
    
    fig.add_annotation(
        text=summary,
        xref="paper", yref="paper",
        x=0.5, y=-0.25,
        showarrow=False,
        font=dict(size=11, color="darkblue"),
        align="center",
        bgcolor="lightyellow",
        bordercolor="orange",
        borderwidth=1,
        width=900
    )
    
    fig.update_layout(
        title=f'Forecast — {value_column} from {os.path.basename(filepath)}',
        xaxis_title='Date',
        yaxis_title=value_column,
        hovermode='x unified',
        height=650,
        margin=dict(b=150)
    )
    
    fig.show()


# ── Run with any dataset ─────────────────────────────────────────────
if __name__ == "__main__":
    
    print("=== Dynamic Forecasting Plugin ===")
    print("Enter your dataset details:\n")
    
    filepath = input("CSV file path (press Enter for default train.csv): ").strip()
    if not filepath:
        filepath = "train.csv"
    
    # Show available columns
    df_preview = pd.read_csv(filepath)
    print(f"\nAvailable columns: {list(df_preview.columns)}")
    
    date_column = input("\nEnter date column name: ").strip()
    value_column = input("Enter value column name: ").strip()
    periods = input("Forecast periods (press Enter for 90): ").strip()
    if not periods:
        periods = 90
    else:
        periods = int(periods)
    
    run_forecast(filepath, date_column, value_column, periods)