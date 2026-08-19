from groq import Groq
import os

def get_forecast_summary(forecast_df, value_column="Sales", periods=90):
    
    avg_forecast = round(forecast_df['yhat'].mean(), 2)
    max_forecast = round(forecast_df['yhat'].max(), 2)
    min_forecast = round(forecast_df['yhat'].min(), 2)
    peak_date = forecast_df.loc[forecast_df['yhat'].idxmax(), 'ds'].strftime('%B %d, %Y')
    low_date = forecast_df.loc[forecast_df['yhat'].idxmin(), 'ds'].strftime('%B %d, %Y')
    growth = round(((forecast_df['yhat'].iloc[-1] - forecast_df['yhat'].iloc[0]) / forecast_df['yhat'].iloc[0]) * 100, 1)

    api_key = os.environ.get("GROQ_API_KEY")
    client = Groq(api_key=api_key)

    prompt = f"""
    You are a friendly business advisor. Based on this {periods}-day forecast for {value_column}, 
    write 4 short bullet points in very simple language that a non-technical business owner can understand.
    
    Forecast data:
    - Average daily {value_column}: {avg_forecast:,}
    - Highest expected on: {peak_date} ({max_forecast:,})
    - Lowest expected on: {low_date} ({min_forecast:,})
    - Overall trend: {"growing" if growth > 0 else "declining"} by {abs(growth)}%
    
    Write exactly 4 bullet points:
    1. 📊 What the numbers mean in simple terms
    2. 🚀 What is going well and should be continued
    3. ⚠️ What needs immediate attention or improvement
    4. ✅ One specific action the business should take this month
    
    Rules:
    - Use simple words, no jargon
    - Be specific with numbers
    - Be direct and actionable
    - Max 2 sentences per bullet point
    """

    response = client.chat.completions.create(
        model="groq/compound-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    import pandas as pd
    from prophet import Prophet
    
    df = pd.read_csv('train.csv')
    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True)
    df = df.groupby('Order Date')['Sales'].sum().reset_index()
    df.columns = ['ds', 'y']
    
    model = Prophet(yearly_seasonality=True, weekly_seasonality=True)
    model.fit(df)
    future = model.make_future_dataframe(periods=90)
    forecast = model.predict(future)
    forecast_only = forecast.tail(90)
    
    summary = get_forecast_summary(forecast_only, value_column="Sales", periods=90)
    print("\n--- GenAI Business Insight ---")
    print(summary)