import pandas as pd
from prophet import Prophet
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from genai_summary import get_forecast_summary

# ── 1. Load & prepare data ──────────────────────────────────────────
df = pd.read_csv('train.csv')
df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True)
df = df.groupby('Order Date')['Sales'].sum().reset_index()
df.columns = ['ds', 'y']
print(f"✅ Data loaded: {len(df)} days of sales data")

# ── 2. Train Prophet ─────────────────────────────────────────────────
model = Prophet(yearly_seasonality=True, weekly_seasonality=True)
model.fit(df)

# ── 3. Forecast next 90 days ─────────────────────────────────────────
future = model.make_future_dataframe(periods=90)
forecast = model.predict(future)
forecast_only = forecast.tail(90)
print(f"✅ Forecast complete: next 90 days predicted")

# ── 4. Get summary ───────────────────────────────────────────────────
summary = get_forecast_summary(forecast_only)
print(summary)

# ── 5. Key numbers for annotation ───────────────────────────────────
avg_forecast = round(forecast_only['yhat'].mean(), 2)
max_forecast = round(forecast_only['yhat'].max(), 2)
min_forecast = round(forecast_only['yhat'].min(), 2)
peak_date = forecast_only.loc[forecast_only['yhat'].idxmax(), 'ds'].strftime('%B %d, %Y')

# ── 6. Plotly Dashboard ──────────────────────────────────────────────
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=df['ds'], y=df['y'],
    name='Historical Sales',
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
    title='🔮 Superstore Sales Forecast — Forecasting Plugin Demo',
    xaxis_title='Date',
    yaxis_title='Sales ($)',
    hovermode='x unified',
    height=650,
    margin=dict(b=150)
)

fig.show()
print("✅ Dashboard rendered in browser!")