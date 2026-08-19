from prophet import Prophet
import pandas as pd
import plotly.graph_objects as go

# Load dataset
df = pd.read_csv('train.csv')

# Keep only date and sales columns
df = df[['Order Date', 'Sales']]

# Convert date and group by day (sum all sales per day)
df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True)
df = df.groupby('Order Date')['Sales'].sum().reset_index()

# Rename to Prophet format
df.columns = ['ds', 'y']

print("Data ready:")
print(df.head())
print(f"Total rows: {len(df)}")

# Train Prophet model
model = Prophet(yearly_seasonality=True, weekly_seasonality=True)
model.fit(df)

# Forecast next 90 days
future = model.make_future_dataframe(periods=90)
forecast = model.predict(future)

print("\nForecast output:")
print(forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(5))

# Plot
fig = go.Figure()

# Historical sales
fig.add_trace(go.Scatter(
    x=df['ds'], y=df['y'],
    name='Historical Sales',
    line=dict(color='blue', width=2)
))

# Forecast line
fig.add_trace(go.Scatter(
    x=forecast['ds'], y=forecast['yhat'],
    name='Forecast',
    line=dict(color='orange', width=2, dash='dash')
))

# Confidence interval upper
fig.add_trace(go.Scatter(
    x=forecast['ds'], y=forecast['yhat_upper'],
    fill=None, line=dict(color='lightgrey'), showlegend=False
))

# Confidence interval lower
fig.add_trace(go.Scatter(
    x=forecast['ds'], y=forecast['yhat_lower'],
    fill='tonexty', line=dict(color='lightgrey'),
    name='Confidence Interval'
))

fig.update_layout(
    title='Superstore Sales Forecast — Next 90 Days',
    xaxis_title='Date',
    yaxis_title='Sales ($)',
    hovermode='x unified'
)

fig.show()
